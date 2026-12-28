"""Builds a hall ahead of time, a few milliseconds per frame, so that its door opens at once.

The building code is ordinary code that knows nothing about frames. It runs in a second thread, but the two threads
never run together: the game hands the turn over with step(), and the builder hands it back at the next breathe() once
its slice of time is used up. geo.Builder calls breathe() for every shape it takes.
"""
import threading
import time
from concurrent.futures import ThreadPoolExecutor

_now = None         # the Ahead whose turn it is, if any
_helpers = ThreadPoolExecutor(3, 'helper')


class _Dropped(BaseException):
    """raised inside the builder when its work is no longer wanted"""


def breathe():
    """called often from building code; gives the turn back to the game when the slice is over"""
    a = _now
    if a is not None and time.perf_counter() >= a.until and threading.current_thread() is a.thread:
        a._yield()


def pause():
    """called from building code at a point where the game may want to go on with what is there"""
    a = _now
    if a is not None and threading.current_thread() is a.thread:
        a._yield()


def patient():
    """is this the builder, with a game that goes on drawing meanwhile? (not at a door that has to open now)"""
    a = _now
    return a is not None and threading.current_thread() is a.thread and a.until - time.perf_counter() < 1e6


def result(future):
    """what a helper thread is working out; the builder hands its turn back until it is there, so the picture never stops for it"""
    while not future.done() and patient():
        _now._yield()
    return future.result()


def away(fn, *args):
    """fn(*args) on a helper thread that runs at the same time as the game: for unpacking files and painting pictures. fn must not touch the scene,
    the letters or anything else the game may be using. Outside the builder it is simply called"""
    return result(_helpers.submit(fn, *args)) if patient() else fn(*args)


def send_up(node, gsg, megabytes=6.0):
    """give the images under node to the graphics card a few at a time, one lot for each frame, instead of all at the first look"""
    if gsg is None or not patient():
        return
    po = gsg.getPreparedObjects(); room = megabytes * 2 ** 20
    for t in node.findAllTextures():
        if t.isPrepared(po) or not t.hasRamImage():
            continue
        t.prepare(po); room -= t.getRamImageSize() * 1.33
        if room < 0:
            room = megabytes * 2 ** 20; pause()
    pause()


class Ahead:
    """one piece of building work, fn(), done in slices"""

    def __init__(self, fn):
        self.fn = fn
        self.done = False
        self.error = None
        self.until = 0.0
        self.slices, self.spent, self.longest, self.inside = 0, 0.0, 0.0, 0.0      # inside: the building alone, without the hand-overs
        self._dropped = False
        self._go, self._back = threading.Semaphore(0), threading.Semaphore(0)
        self.thread = threading.Thread(target=self._run, name='build-ahead', daemon=True)
        self.thread.start()

    def _run(self):
        self._go.acquire(); self._t0 = time.perf_counter()
        try:
            if not self._dropped:
                self.fn()
        except _Dropped:
            pass
        except BaseException as e:
            self.error = e
        self.done = True
        self._back.release()

    def _yield(self):
        self.inside += time.perf_counter() - self._t0
        self._back.release(); self._go.acquire(); self._t0 = time.perf_counter()
        if self._dropped:
            raise _Dropped()

    def step(self, seconds):
        """let the builder work for about this long; True when all of the work is finished"""
        global _now
        if self.done:
            return True
        t = time.perf_counter(); self.until = t + seconds
        _now = self
        self._go.release(); self._back.acquire()
        _now = None
        t = time.perf_counter() - t
        self.slices += 1; self.spent += t
        if seconds < 1:
            self.longest = max(self.longest, t)
        if self.error is not None:
            raise self.error
        return self.done

    def push(self, seconds, enough=lambda: False):
        """work for this long even when the builder has to wait for a helper: for the dark veil, where nobody sees a picture. True once enough() or done"""
        end = time.perf_counter() + seconds
        while not self.done and not enough():
            left = end - time.perf_counter()
            if left <= 0:
                return False
            t = time.perf_counter(); self.step(left)
            if time.perf_counter() - t < 0.0005:
                time.sleep(0.001)                       # it is waiting for a file
        return True

    def finish(self, enough=None):
        """do all that is left, now; or, with enough(), only until it says so at a pause()"""
        while not (enough is not None and enough()) and not self.step(1e9):
            pass

    def drop(self):
        """stop here; what was built so far is for the owner to clean up"""
        if not self.done:
            self._dropped = True
            self.step(0)
