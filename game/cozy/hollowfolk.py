"""The people of Hollow Town (stage C3 of the living cities): who they are, where they stand and every line they say. Data only; townsfolk.py brings them to life.
How the lists are written is told at the top of kettlefolk.py. Hollow Town is eerie and kind: nobody here wants to frighten anybody, except once a year, on request."""

INK, MOSS, PLUM, RUST, BONE, NIGHT, TEAL = (.16, .16, .20), (.24, .30, .22), (.34, .22, .34), (.46, .26, .18), (.62, .58, .48), (.18, .22, .32), (.18, .34, .34)

PEOPLE = (
    # ------------------------------------------------ behind the doors
    dict(name='Crumbwick', job='the night baker', fig=('maker', 'mole'), dye=(NIGHT, BONE), tools='spoon bowl', clip='stir', **{'in': 'nbakery'}, spot=(1.6, 8.6, 20), lines=(
        "I bake from dusk to dawn. Bread that has never seen the sun is much calmer.",
        "Nell sells in the square, I sell under the ground lamp. Same dough, different secrets.",
        "The rolls with two raisins are looking at you. That is all they do. It is quite friendly.",
        "Sixpence brings the flour by boat, and never makes a ripple. I once counted.",
        "Take the back door if you like quiet. It opens among the lantern trees.")),
    dict(name='Pip-Pip', job='who draws the faces on the rolls', fig=('ghost', 'small'), size=.85, tools='brush', clip='stir', **{'in': 'nbakery'}, spot=(-2.6, 3.8, 30), lines=(
        "This one is surprised. This one is VERY surprised. This one has just met you.",
        "I cannot eat them. I float. But I can smell them all the way through.",
        "Crumbwick says no teeth on the faces. I gave one of them teeth. We sold it to Professor Grin.",
        "Bun with a smile, bun with a frown, bun that is thinking about boats.")),
    dict(name='Ottoline Veil', job='who reads tea, cards and gloves', fig=('cloak', 'shawl'), dye=(PLUM, (.62, .46, .24)), tools='crystal', clip='polish', **{'in': 'fortune'}, spot=(0.0, 7.4, 0), lines=(
        "Sit. I see a door. You came through it. You see? It works.",
        "Madame Wisp in the square reads the future. I read the day before yesterday. It is far more accurate.",
        "The three cups on my table move when nobody watches. Try to watch.",
        "Your left glove is luckier than your right one. You have no gloves? That explains everything.",
        "I told Barnabus Tick what time it is. He was grateful. Nobody ever tells him.")),
    dict(name='Third Cousin Mortimer', job='who is only visiting', fig=('ghost', 'scarf'), tools='cup', clip='polish', **{'in': 'fortune'}, spot=(-3.2, 4.4, 40), lines=(
        "I came to ask Ottoline when I shall leave. She said: later. That was eighty years ago.",
        "I am the voice in the curtain. Do not tell the customers. They tip better.",
        "Pale Agnes is my cousin on the foggy side.",
        "The carpet is new. Well. New to me.")),
    dict(name='Isolde Wick', job='who makes lanterns', fig=('traveller', 'owl'), dye=((.44, .24, .16), (.68, .52, .26)), tools='hammer', clip='hammer', **{'in': 'lanterns'}, spot=(2.4, 6.8, -30), lines=(
        "A lantern is a small room for a small guest. Make the guest comfortable.",
        "Green glass for the way out, amber for the way home. Tobias taught me that, and he should know.",
        "Hang the light you like best over the bench. The others will not mind. They have each other.",
        "Crispin sells them, I make them, and Old Tobias breaks them. It keeps the three of us in work.",
        "The big one in the middle has never gone out. We do not talk about it, so that it does not notice.")),
    dict(name='Glim', job='who holds the light', fig=('critter', 'mouse'), size=.78, dye=(NIGHT, (.66, .50, .22)), tools='', clip='wave', **{'in': 'lanterns'}, spot=(-2.8, 4.2, 30), lines=(
        "I hold the light while Isolde works. It is the most important job. If I sneeze it gets dark.",
        "When I am big I will carry the long pole and light the whole street with one jump.",
        "I named every lantern on the ceiling. That one is also called Glim. It was a busy day.",
        "Moth and I play lamp tag. Moth is always it.")),
    dict(name='Hedda Tallow', job='mistress of the candle works', fig=('maker', 'pig'), dye=((.52, .46, .34), (.34, .22, .20)), tools='spoon', clip='stir', **{'in': 'wax'}, spot=(-1.8, 7.0, 40), lines=(
        "Dip, wait, dip, wait. People say it is slow. People have never been a candle.",
        "The candles for the graveyard are the fat ones. They have a long night and good company.",
        "Brother Ash buys a candle for every year of the bell. I have stopped asking how many that is. I just bring the cart.",
        "The bees that make my wax work at night. They wear nothing special. They just know the way.",
        "My sister Berry works at the undertaker's. She laughs louder than I do. It is a loud family.")),
    dict(name='Stub', job='who trims the wicks', fig=('cloak', 'patches'), size=.86, dye=(MOSS, BONE), tools='', clip='polish', **{'in': 'wax'}, spot=(3.4, 4.2, -40), lines=(
        "I used to be taller. That is a candle joke. I have eleven of them.",
        "What does a candle say to another candle? Going out tonight? That is another one.",
        "Hedda says my jokes burn slowly. She means it kindly. I think.",
        "I trimmed a wick so well that it lit itself out of gratitude.")),
    dict(name='Tilda Hollis', job="the clockmaker's daughter", fig=('critter', 'fox'), dye=(TEAL, (.62, .46, .24)), tools='hammer', clip='polish', **{'in': 'clocks'}, spot=(2.2, 6.6, -20), lines=(
        "Father says every clock in town stopped at the same minute. I say they are all waiting for the same thing.",
        "I got four of them going again. They go backwards. I am counting that as four.",
        "There is a stair at the back up to the clock walk. From there you can see all the wrong times at once.",
        "Barnabus Tick winds things that should not be wound. Last week it was a cat.",
        "The little hand is patient, the long hand is nervous, and the bird does not care about either.")),
    dict(name='Barnabus Tick', job='who winds things up', fig=('maker', 'tortoise'), dye=((.30, .28, .24), RUST), tools='book', clip='read', **{'in': 'clocks'}, spot=(-3.0, 4.8, 40), lines=(
        "I am exactly on time. For which day, that is the question.",
        "I have wound this shop every evening since before it was evening.",
        "Tilda has quick fingers. I have slow ones. Together we are exactly right twice a day.",
        "Hush. Hear that? No? That is the sound of a clock thinking.")),
    dict(name='Signor Felt', job='who pulls the strings', fig=('maker', 'cat'), dye=((.44, .18, .20), INK), tools='', clip='talk', **{'in': 'puppets'}, spot=(3.2, 8.4, -30), lines=(
        "I pull the strings, the puppets do the acting. On Mondays it is the other way round.",
        "Our great play has one act, no end, and a very good hat.",
        "The big playhouse next door is closed. And yet every night somebody claps in there. We bow, to be polite.",
        "Take the cross of wood and lift it. Slowly! He has not danced since supper.",
        "Marigold Moth sewed all the costumes. The dragon asked for pockets.")),
    dict(name='Little Oh', job='who is certainly not a puppet', fig=('ghost', 'round'), size=.8, tools='', clip='wave', **{'in': 'puppets'}, spot=(-3.0, 3.4, 40), lines=(
        "I am NOT a puppet. Look. No strings. I checked twice.",
        "I sit in the first row at every show. I also sit in the last row. I am quick.",
        "The dragon is my favourite. He forgets his words as well.",
        "Professor Grin laughed so much once that we had to look for his hat until morning.")),
    dict(name='Lady Muslin', job='who pours the tea', fig=('ghost', 'bonnet'), tools='cup', clip='polish', **{'in': 'ghosttea'}, spot=(1.8, 6.8, -10), lines=(
        "One lump or two? It makes no difference to us, it falls straight through. But one likes to be asked.",
        "The living are very welcome. Please do not sit on Mister Hem. He is the chair by the window. No, IN the chair.",
        "The pot is never empty and never quite full. We have grown used to each other.",
        "Pale Agnes learned her manners here. I taught her to knock before walking through a wall.",
        "Out of the window you can see the fog come in. It takes the corner table. It always does.")),
    dict(name='Mister Hem', job='who is in the chair by the window', fig=('ghost', 'round'), dye=((.50, .56, .60), (.36, .40, .52)), tools='book', clip='read', **{'in': 'ghosttea'}, spot=(-3.4, 5.8, 60), lines=(
        "I have been reading this page for a century. It is a very good page.",
        "People keep sitting on me. It is warm. I do not complain.",
        "Once a year I turn the page. We make a little party of it. There is cake that nobody can eat.",
        "Sexton Mull digs so tidily. I had him do my own. Lovely corners.")),
    dict(name='Professor Grin', job='the cheerful undertaker', fig=('cloak', 'hat'), dye=(INK, (.62, .36, .22)), tools='', clip='wave', **{'in': 'under'}, spot=(1.4, 6.2, -10), lines=(
        "Come in, come in! No appointment? Splendid! Nobody ever has one!",
        "We bury hats, old boots, bad habits and one very tired sofa. People we leave in peace.",
        "A good funeral has three things: flowers, a brass band, and cake. Mostly cake.",
        "Yellow curtains! Berry's idea. The room was so grey that the ghosts complained.",
        "I collect jokes. I keep them in the small drawers. Pull one out, go on.")),
    dict(name='Berry Tallow', job='who arranges the flowers', fig=('maker', 'goose'), dye=((.58, .34, .40), (.62, .58, .48)), tools='basket', clip='talk', **{'in': 'under'}, spot=(-2.6, 4.0, 30), lines=(
        "Ha! You should see your face! Nobody expects the yellow curtains!",
        "White for sorry, red for remember, orange because we had orange left.",
        "Hedda over at the candle works is my sister. She got the wax, I got the laugh.",
        "Wren waters the flowers up the hill. She talks to every stone and gets the names right.")),
    dict(name='Sister Dong', job='who listens to the bell', fig=('cloak', 'keeper'), dye=((.24, .26, .30), (.62, .46, .24)), tools='', clip='idle', **{'in': 'belltower'}, spot=(2.0, 5.4, -30), lines=(
        "Pardon? You must speak up. I am the bell's best friend.",
        "Brother Ash rings, I listen. Somebody has to tell the bell that it did well.",
        "There are ninety steps. I count them going up. Going down I count the reasons I went up.",
        "Three ropes hang here. One rings the bell. One rings a very small bell. One is a cat.",
        "From the top you see every light in town, and between them all the ones we have not lit yet.")),
    dict(name='Mother Corvin', job='innkeeper of the Raven', fig=('traveller', 'badger'), dye=((.30, .20, .28), BONE), tools='cup', clip='polish', **{'in': 'raven'}, spot=(-3.2, 8.4, 30), lines=(
        "The last inn before the dark, love. And the first one after it.",
        "Room four hums. Room five hums along. We charge the same for both.",
        "Shadow is the inn cat. She goes where she likes. Mostly that is where the fish is.",
        "The ravens pay for their perch in buttons. I have never had to buy a button in my life.",
        "Coachman Hush drove in a hundred years ago and ordered soup. It is still too hot, he says.")),
    dict(name='Coachman Hush', job='whose soup is too hot', fig=('cloak', 'hat'), dye=(NIGHT, INK), tools='spoon bowl', clip='stir', **{'in': 'raven'}, spot=(3.6, 5.6, -50), lines=(
        "Shh. My horse is asleep. You cannot see her? Good. She is shy.",
        "I drive the night coach. It leaves when the soup is cold.",
        "Old Tobias borrows my horse for the lamp cart. She likes him. He hums.",
        "I have driven every road out of town. They all turn round and come back. Polite roads.")),
    dict(name='Fable', job='a travelling teller of tales', fig=('critter', 'fox'), dye=((.36, .24, .38), (.60, .44, .22)), tools='lute', clip='play', **{'in': 'raven'}, spot=(4.6, 9.6, -60), lines=(
        "Give me a word and I will give you a story. Turnip? Oh, that is a sad one.",
        "I know one ghost story in which nobody is frightened. Lady Muslin asks for it every week.",
        "Mother Corvin lets me stay for one song a night. I owe her four hundred songs.",
        "Once upon a time there was somebody exactly like you, who was about to order the soup.")),
    dict(name='Miss Hush-Hush', job='the librarian', fig=('traveller', 'owl'), dye=(MOSS, PLUM), tools='book', clip='read', **{'in': 'whispers'}, spot=(-2.8, 6.0, 30), lines=(
        "In most libraries you must be quiet. In this one the books are the ones who whisper.",
        "Put your ear to the third shelf. That is a cookbook. It is very excited about leeks.",
        "Coachman Hush is my brother. We have never had a loud conversation. We had one long one.",
        "The oldest book starts with 'As I was saying'. Nobody knows what came before.",
        "Return them whenever you wish. They know the way.")),
    dict(name='Inkling', job='who puts the books back', fig=('critter', 'rabbit'), size=.82, dye=(INK, BONE), tools='basket', clip='polish', **{'in': 'whispers'}, spot=(3.0, 4.0, -40), lines=(
        "I put them back in the order of who likes whom.",
        "The atlas and the poems are not speaking at the moment. Give them until Thursday.",
        "Mister Hem has had the same book out for a hundred years. The fine is one hundred cakes.",
        "Up on the gallery there is a book with your name on it. It is empty. Lucky you.")),
    dict(name='Old Quiet', job='keeper of the crypt', fig=('cloak', 'shawl'), dye=((.26, .30, .30), (.44, .48, .44)), tools='crook', clip='hold', **{'in': 'crypt'}, spot=(2.6, 7.6, -30), lines=(
        "Mind your head. And mind the echo, it is older than the chapel.",
        "Light the five candles in the order in which they lean. They will tell you the rest.",
        "Nobody lies here. Only the old choir sleeps in the wall, and that is a pipe with wind in it.",
        "Up there it is a ruin. Down here it was never told. So it is still quite new.",
        "Hedda sends me the crooked candles. Straight ones have no character.")),
    # ------------------------------------------------ out in the streets
    dict(name='Marigold Moth', job='who sews for the night market', fig=('ghost', 'scarf'), dye=((.60, .46, .30), (.44, .24, .34)), tools='knitting', clip='polish', at=(-150.0, 48.6), face=0, lines=(
        "Scarves! Warm ones, cold ones, and one that you only feel on Sundays!",
        "I sewed the dragon at The Little Strings. He wanted pockets. For what? He will not say.",
        "Moonlight is the best thread. It never knots, but you must finish before breakfast.",
        "Isolde's lanterns and my cloth: she gives it light, I give it something to shine through.")),
    dict(name='Jonah Turnip', job='who sells pumpkins and denies it', fig=('maker', 'hog'), dye=((.44, .28, .16), MOSS), tools='basket', clip='wave', at=(-141.6, 63.8), face=-90, lines=(
        "These are not pumpkins. These are turnips with ambition.",
        "That one winked at you. That will be one penny more.",
        "Crumbwick makes a pie of them. The pie winks as well.",
        "The market opens when the sun goes home. The sun went home years ago. We never close.")),
    dict(name='Moth', job='who is always it', fig=('critter', 'mouse'), size=.72, dye=(PLUM, BONE), tools='', clip='wave', at=(-146.0, 23.4), face=30, lines=(
        "Tag! No? You do not know the rules? There are no rules! Tag!",
        "Glim holds the light and I run round it. That is called a game.",
        "If you stand under a lantern tree and close your eyes it is still bright. I tested it.",
        "I am not scared of anything. Except geese. Berry is fine. Berry is a nice goose.")),
    dict(name='Sixpence', job='the ferrywoman in the fog', fig=('cloak', 'keeper'), dye=(TEAL, INK), tools='crook', clip='hold', at=(-132.4, 176.0), face=-90, lines=(
        "One penny there, and back you may think about it.",
        "The fog is not empty. It is full of fog.",
        "I hear Crumbwick's oven from here. When it sighs, the bread is done and I cast off.",
        "Do not count the boats. They get shy, and then there is one fewer.",
        "Sister Dong rings me home when I cannot see the bank. I ring back with a spoon.")),
    dict(name='Gutterby', job='the old rope maker', fig=('maker', 'frog'), dye=((.40, .36, .28), TEAL), tools='rod', clip='hold', at=(-148.4, 143.6), face=90, lines=(
        "I fish for whatever the fog drops. Hats, mostly. One Tuesday.",
        "Every bell rope in town is mine. If it rings true, thank the rope.",
        "Hedda's wax keeps my ropes dry. My ropes keep Hedda's cart shut. That is how a town works.",
        "There is a big one down there. It says good evening. I say it back.")),
    dict(name='Constance Cog', job='who sweeps up lost minutes', fig=('traveller', 'ram'), dye=((.30, .34, .40), (.62, .46, .24)), tools='broom', clip='sweep', at=(143.0, 74.0), face=60, lines=(
        "You would not believe how many minutes people drop in this street.",
        "I keep them in a jar. When Tilda is late, I lend her five.",
        "The gate says ten past ten, the shop says ten to four, and my stomach says supper. I trust my stomach.",
        "Up on the clock walk the wind blows the seconds about. Lovely in autumn.")),
    dict(name='The Night Watchman', job='who watches the night', fig=('cloak', 'hat'), dye=((.22, .26, .22), (.56, .44, .22)), tools='', clip='idle', at=(127.0, 97.0), face=20, lines=(
        "I watch the night. So far it has behaved.",
        "Ten o'clock and all is well. Every clock agrees with me on one of those two things.",
        "I sleep in the daytime, but there has not been one for a while.",
        "Constance sweeps below, I watch above. Between us nothing gets lost except the time.")),
    dict(name='Esmeralda Drape', job='who has waited for the curtain', fig=('ghost', 'bonnet'), dye=((.62, .34, .40), (.44, .20, .28)), tools='', clip='talk', at=(153.6, 184.0), face=20, lines=(
        "It opens tonight. It has opened tonight for a hundred years, and I have never missed it.",
        "I have a ticket for row one, seat one. The paper is gone, but I remember the ticket perfectly.",
        "Signor Felt says somebody claps in there. Of course somebody claps. I trained them myself.",
        "Shall I tell you how the play ends? Nobody knows! Is that not wonderful?")),
    dict(name='Bartleby', job='who sells tickets for nothing', fig=('maker', 'squirrel'), dye=((.44, .20, .24), BONE), tools='book', clip='read', at=(138.8, 182.0), face=30, lines=(
        "One ticket for the closed play? Excellent choice. It is very well reviewed by people who were not there.",
        "Sold out! No, wait. Nobody came. Sold in!",
        "Esmeralda has the first ticket I ever sold. I was very young. So was the ink.",
        "Go round to the back. The stage door is locked, but it likes a knock.")),
    dict(name='The Prompter', job='who whispers the next line', fig=('ghost', 'small'), tools='book', clip='read', at=(150.4, 208.0), face=0, lines=(
        "Psst. Your next line is: hello.",
        "I know every word of the play. I am the only one who comes to work.",
        "When they forget, I whisper. Nobody has forgotten for a hundred years, because nobody has spoken.",
        "Miss Hush-Hush and I exchange whispers by post.")),
    dict(name='Sexton Mull', job='who digs very tidily', fig=('maker', 'mole'), dye=((.36, .30, .22), MOSS), tools='broom', clip='sweep', at=(-153.6, 306.0), face=60, lines=(
        "A good hole has four corners and no surprises.",
        "I dig, Wren plants, Professor Grin tells a joke. Nobody has ever complained.",
        "The names on the stones wear off. So Wren reads them out on Sundays, to keep them fresh.",
        "Pumpkins grow very well here. I do not ask, and they do not tell.")),
    dict(name='Granny Loam', job='who grows moon carrots', fig=('traveller', 'badger'), dye=(MOSS, (.60, .40, .20)), tools='basket', clip='polish', at=(-153.0, 335.6), face=80, lines=(
        "Moon carrots. You plant them upside down and they grow toward you.",
        "I have lived by the graveyard for sixty years. The neighbours are lovely. Never a loud party. Well. One.",
        "Mull thinks I do not know who takes my carrots. It is him. I plant a row for him.",
        "The bell at the top of the hill waters my garden. It shakes the dew off the trees.")),
    dict(name='Alder', job='who tends the oldest tree', fig=('cloak', 'patches'), dye=((.30, .34, .22), (.40, .30, .22)), tools='crook', clip='hold', at=(-6.4, 328.4), face=20, lines=(
        "This tree was here before the hill. The hill came to sit under it.",
        "It drops one leaf for every secret. In autumn everybody knows everything.",
        "Fable came to ask it for a story. They both slept until noon.",
        "Go up at night and look down. The lanterns below are the best flowers we have.")),
    dict(name='Clover', job='who keeps the coach yard', fig=('critter', 'rabbit'), dye=((.40, .28, .20), NIGHT), tools='broom', clip='sweep', at=(121.0, 309.0), face=-30, lines=(
        "Four horses, no horse to be seen, and I still have to sweep up after them. Explain that.",
        "Hush says his horse likes apples. The apples do disappear. So.",
        "The lamp cart comes through here once a night. Tobias lets me ring the bell on it.",
        "If a coach arrives and nobody gets out, say good evening anyway. They tip.")),
    dict(name='Percival Plume', job='who speaks for the ravens', fig=('traveller', 'ram'), dye=(INK, (.36, .30, .44)), tools='book', clip='talk', at=(96.0, 312.6), face=50, lines=(
        "The ravens wish to say that you have a very shiny button. I advise you to hold it.",
        "They know every name in town. They only pretend to say 'krah'.",
        "Mother Corvin feeds them at midnight. They have voted her queen. She does not know.",
        "When the bell strikes they all fly up and come down in a different order. It is a letter. I am still learning to read.")),
    dict(name='Dilly Fen', job='who sells tea to the fog', fig=('maker', 'frog'), dye=(NIGHT, (.58, .52, .42)), tools='cup', clip='polish', at=(-78.6, 247.2), face=200, lines=(
        "Lady Muslin serves inside, I serve outside. The fog prefers a table with a view.",
        "Hot in the cup, cool on the nose. Best evening there is.",
        "Three cups for the fog and it still has not paid. But it always leaves the table clean.",
        "Sixpence goes by at a quarter to. A quarter to what, she will not say.")),
)

THREADS = (
    dict(key='h_minute', name='The minute that went missing', steps=(
        ('Tilda Hollis', "Every clock stopped at the same minute. So where did that minute GO? Ask Constance Cog, she sweeps the street."),
        ('Constance Cog', "I swept it up, yes. It was a big one. It had a tune in it. I gave it to Sister Dong, she likes round things."),
        ('Sister Dong', "Ah, that one! I hung it in the bell. That is why the bell holds its breath before it strikes. Shall we tell the girl?"),
        ('Tilda Hollis', "It is in the BELL? Then the clocks are not broken. They are listening for it. I shall stop repairing them at once."))),
    dict(key='h_ticket', name='Row one, seat one', steps=(
        ('Esmeralda Drape', "My ticket is only a memory now, and Bartleby is so strict. Would you ask him whether a remembered ticket counts?"),
        ('Bartleby', "Row one, seat one? I sold that to somebody with a red ribbon. The Prompter wrote down every guest. Round the back."),
        ('The Prompter', "Psst. Page one: 'Miss Drape, red ribbon, laughs in the right places.' She was not a guest. She was the leading lady. She forgot. So did we."),
        ('Esmeralda Drape', "The leading... Oh. OH. Then it was never the curtain that kept me waiting. It was the other way round. Tonight, then. Truly tonight."))),
    dict(key='h_horse', name='The horse nobody sees', steps=(
        ('Clover', "I have swept after that horse for years and never seen her. Is she even real? Ask Coachman Hush, but softly."),
        ('Coachman Hush', "Real? She is the realest horse there is. She hid because a boy laughed at her ears. Granny Loam knows what she likes."),
        ('Granny Loam', "Big ears hear carrots growing. Tell her that, and take this moon carrot. She will know who it is from."),
        ('Clover', "The carrot floated. Then it crunched. Then something very soft breathed on my hat. I am never washing this hat."))),
    dict(key='h_pages', name="Mister Hem's next page", steps=(
        ('Inkling', "Mister Hem's book is a hundred years late. Not that we mind the book. We only want to know whether it has a happy end. Ask him?"),
        ('Mister Hem', "The end? I have never dared to look. What if it stops? Miss Hush-Hush wrote the card in it. Ask her what the last page says."),
        ('Miss Hush-Hush', "The last page says: 'Turn back, the first page has missed you.' It is a round book. They are very rare."),
        ('Mister Hem', "Round! Then I can turn as many as I like! Lady Muslin! Cake! TWO pages today!"))),
    dict(key='h_joke', name='The twelfth joke', steps=(
        ('Stub', "I have eleven candle jokes. A dozen would be proper. Professor Grin keeps jokes in drawers. Would he lend me one?"),
        ('Professor Grin', "A candle joke! Drawer nine. Empty! Somebody borrowed it. Berry, who borrowed the... Ask Little Oh at the puppets."),
        ('Little Oh', "I took it! It was so good that I laughed it all up. But I remember how it ends: '...and THAT is why I never go out!'"),
        ('Stub', "'And that is why I never go out.' Oh, that is good. Now I only need the beginning. I have all night. I am a candle person."))),
    dict(key='h_lamp', name='The lamp that is not on the list', steps=(
        ('Isolde Wick', "I made three hundred lanterns for the town. Tobias says he lights three hundred and one. Ask the watchman, he counts at night."),
        ('The Night Watchman', "Three hundred and one, every night. The extra one moves. It goes up the graveyard hill at ten and comes down at eleven."),
        ('Alder', "That is Wren's friend, the little light that never had a lamp. It comes to sit in the tree. I leave a branch free."),
        ('Isolde Wick', "A light without a lamp? In MY town? Give me an evening. Something small, with a round door. It may come and go as it likes."))),
)

MORE = {
    'Old Tobias': ("I light three hundred lamps and one more. Isolde says that cannot be. It is, though.", "My cart is pulled by a horse you cannot see. Keep a carrot in your pocket and you will feel her.", "Dark is only a street I have not been to yet."),
    'Wren': ("I read the old names out loud on Sundays. Some of them say thank you.", "Sexton Mull digs the corners, I plant the corners. We never fight about the middle.", "The night flowers up the hill open when you hum."),
    'Madame Wisp': ("My colleague Ottoline looks backwards. I look forwards. We meet for lunch.", "You will go up a hill, over a bridge, and into a shop that smells of wax. Not in that order.", "The cards are tired tonight. They all came up as cats."),
    'Brother Ash': ("The great bell is up on the hill now. This one is its little brother.", "Gutterby makes my ropes. They never slip. They do hum.", "At midnight I ring twelve. At one I ring twelve again, because it was so nice."),
    'Nell': ("Crumbwick took over the big oven in the Lantern Quarter. I kept the good recipe.", "One bun for you, one for whoever is standing behind you.", "Midnight is just very early breakfast."),
    'Mister Hollis': ("My daughter runs the shop now. I am allowed to dust.", "It is ten to four. It has been ten to four for a very comfortable time.", "A stopped clock is a clock that has found a moment it likes."),
    'Pale Agnes': ("I knocked before I floated in! Lady Muslin would be so proud.", "Third Cousin Mortimer owes me a visit. He says he is still on one.", "Do I look pale? Oh good. I was worried I had caught some colour."),
    'Crispin': ("Isolde makes them so well that I have trouble giving them away. So I sell them.", "A green one shows the way out. An amber one shows the way back. Buy both, trust me.", "The whole Lantern Quarter is one long shop window. I just stand at the front of it."),
}

# busy people without a name: u, v, face, (kind, which), tools, movement
SCENES = (
    (-158.2, 49.4, 180, ('cloak', 'patches'), 'basket', 'talk'), (-157.0, 47.0, 0, ('ghost', 'round'), 'basket', 'talk'), (-141.0, 49.6, 180, ('maker', 'goose'), 'basket', 'talk'), (-150.6, 69.4, 0, ('cloak', 'shawl'), 'cup', 'polish'), (-157.4, 65.0, 170, ('critter', 'bear'), 'basket', 'idle'), (-158.8, 63.6, 150, ('ghost', 'small'), '', 'wave'),          # the night market
    (-141.8, 69.6, 0, ('cloak', 'keeper'), 'lute', 'play'), (-144.6, 71.8, 40, ('traveller', 'otter'), '', 'talk'), (-160.6, 74.6, 175, ('maker', 'tortoise'), 'basket', 'idle'), (-161.6, 73.2, 178, ('cloak', 'hat'), 'basket', 'idle'),          # a player and a queue for bread
    (-152.6, 24.8, 90, ('ghost', 'bonnet'), 'cup', 'polish'), (-155.6, 24.2, -90, ('maker', 'cat'), 'cup', 'talk'), (-151.0, 158.2, 30, ('maker', 'pig'), 'spoon', 'stir'), (-151.2, 178.6, 150, ('cloak', 'patches'), 'spoon', 'stir'), (-152.4, 164.8, 90, ('critter', 'fox'), 'basket', 'polish'), (-150.6, 196.8, -40, ('maker', 'hog'), 'hammer', 'hammer'),          # the wharf
    (-128.2, 158.0, -90, ('traveller', 'otter'), 'rod', 'hold'), (142.8, 38.0, 90, ('cloak', 'hat'), 'book', 'read'), (148.6, 99.0, -90, ('traveller', 'owl'), 'cup', 'polish'), (163.6, 77.2, 40, ('maker', 'squirrel'), 'hammer', 'hammer'), (173.0, 68.0, -60, ('maker', 'tortoise'), 'hammer', 'hammer'), (166.4, 70.4, 90, ('cloak', 'keeper'), '', 'talk'), (168.4, 70.6, -90, ('critter', 'mouse'), '', 'talk'),          # the clockmakers
    (140.0, 160.0, 90, ('ghost', 'scarf'), '', 'talk'), (142.2, 160.2, -90, ('cloak', 'shawl'), '', 'talk'), (160.4, 172.6, 20, ('maker', 'frog'), 'lute', 'play'), (163.0, 170.8, -20, ('ghost', 'round'), '', 'wave'), (147.0, 176.4, 180, ('cloak', 'hat'), '', 'idle'), (149.4, 176.8, 176, ('ghost', 'bonnet'), '', 'idle'), (159.0, 208.6, 80, ('maker', 'cat'), 'broom', 'sweep'),          # waiting for the play
    (-66.0, 246.8, 170, ('ghost', 'round'), 'cup', 'polish'), (-69.4, 245.2, 200, ('ghost', 'scarf'), 'cup', 'talk'), (-20.0, 244.6, 0, ('cloak', 'keeper'), 'rod', 'hold'), (56.0, 243.6, 0, ('critter', 'bear'), 'rod', 'hold'), (80.0, 243.7, 20, ('ghost', 'small'), '', 'wave'), (142.0, 245.4, 90, ('maker', 'mole'), 'broom', 'sweep'),          # along the canal
    (-120.0, 280.2, 30, ('cloak', 'patches'), 'broom', 'sweep'), (-72.0, 286.0, 180, ('ghost', 'bonnet'), 'book', 'read'), (12.0, 280.2, 0, ('ghost', 'round'), '', 'talk'), (14.0, 279.8, -40, ('ghost', 'scarf'), '', 'talk'), (-86.0, 306.0, 60, ('cloak', 'shawl'), 'basket', 'polish'), (-55.0, 335.0, 100, ('ghost', 'small'), 'lute', 'play'), (-55.4, 338.0, 60, ('ghost', 'round'), '', 'wave'), (44.0, 326.0, 60, ('traveller', 'ram'), 'basket', 'polish'),          # the graveyard
    (114.0, 290.4, 150, ('cloak', 'keeper'), '', 'talk'), (115.8, 291.6, -60, ('maker', 'pig'), 'cup', 'talk'), (102.6, 315.6, 100, ('traveller', 'badger'), 'cup', 'polish'), (125.4, 299.0, -40, ('critter', 'fox'), 'bowl', 'polish'), (161.6, 325.4, 40, ('cloak', 'hat'), 'book', 'read'), (167.0, 324.6, -30, ('ghost', 'small'), 'book', 'read'), (140.0, 339.6, 90, ('maker', 'goose'), 'basket', 'idle'),          # the raven's rest
)

WALKS = (
    dict(p=((0, 124), (0, 212)), side=4.4, n=9), dict(p=((-36, 124), (-36, 210)), side=2.6, n=4), dict(p=((36, 124), (36, 210)), side=2.6, n=4), dict(p=((-100, 108), (-28, 108)), side=2.6, n=4), dict(p=((28, 108), (100, 108)), side=2.6, n=4),
    dict(p=((-108, 12), (-108, 208)), side=2.7, n=5), dict(p=((108, 12), (108, 208)), side=2.7, n=5), dict(p=((-126, 217), (170, 217)), side=2.6, n=10), dict(p=((-128, 250), (172, 250)), side=1.5, n=12),
    dict(p=((-112, 36), (-124, 38), (-134, 44), (-137.6, 60), (-150, 77), (-148, 86), (-140, 94), (-128, 96), (-112, 92)), side=.9, n=9), dict(p=((-148, 88), (-156, 98), (-158, 112), (-158, 126), (-158, 210)), side=1.2, n=7), dict(p=((-124, 38), (-129, 26), (-142, 18), (-160, 19)), side=.7, n=4), dict(p=((-154, 56), (-154, 74)), side=.9, n=3),
    dict(p=((-126, 130), (-126, 210)), side=1.0, n=4), dict(p=((112, 60), (146, 60)), side=1.4, n=4), dict(p=((146, 14), (146, 134), (146, 148)), side=1.6, n=9), dict(p=((112, 166), (136, 166)), side=1.6, n=4), dict(p=((114, 126), (138, 126)), side=1.0, n=2), dict(p=((154, 126), (172, 126)), side=1.0, n=2),
    dict(p=((-36, 222), (-36, 230), (-36, 244), (-36, 250), (-36, 264), (-36, 270), (-36, 290), (-36, 296), (-36, 316), (-36, 322), (-36, 334)), side=1.6, n=9, deck=True), dict(p=((-130, 283), (44, 283)), side=.8, n=8), dict(p=((-98, 309), (20, 309)), side=.7, n=6), dict(p=((-156, 256), (-156, 346)), side=1.0, n=5),
    dict(p=((0, 222), (0, 230), (0, 244), (0, 262)), side=1.4, n=4, deck=True), dict(p=((108, 222), (108, 230), (108, 244), (108, 286)), side=1.6, n=6, deck=True), dict(p=((64, 256), (64, 338)), side=1.0, n=4), dict(p=((68, 341.6), (172, 341.6)), side=1.0, n=5), dict(p=((164, 256), (164, 318)), side=1.0, n=4),
)
CHILDREN = ((-150, 61, 0.1, 0), (-160, 21, 3.0, 4), (138, 170, 3.6, 4), (112, 303, 5.0, 5), (-64, 303, 4.4, 4), (170, 73, 3.0, 3))          # a middle, a radius, how many run round it

# who fills the streets
CAST = dict(walk=(('cloak', 'keeper'), ('ghost', 'round'), ('maker', None), ('cloak', 'patches'), ('ghost', 'scarf'), ('traveller', None), ('cloak', 'hat'), ('ghost', 'bonnet'), ('critter', None), ('cloak', 'shawl')), tools=('basket', None, None, 'book', None, 'crook', None), door='basket',
            kids=(('ghost', 'small'), ('critter', 'mouse'), ('ghost', 'small'), ('maker', 'squirrel'), ('critter', 'rabbit')))
CROW = ((.07, .07, .09), (.12, .11, .15)); BLACK = ((.09, .09, .11), (.16, .15, .18))
BEASTS = (('pigeon', -36, 332, 3.0, 5, CROW), ('pigeon', 94, 296, 2.4, 5, CROW), ('pigeon', -128, 279, 2.6, 4, CROW), ('pigeon', 150, 156, 3.0, 5, CROW), ('pigeon', -150, 58, 1.6, 3, CROW), ('cat', 118, 314, 3, 2, BLACK), ('cat', -151, 155, 2.4, 2, BLACK), ('cat', 146, 80, 2.4, 1, BLACK), ('cat', -90, 247, 2.4, 1, BLACK), ('rabbit', -100, 300, 3, 3))

RIDE = dict(model='hol_lampcart', p=((108, 14), (108, 211), (102, 217), (-102, 217), (-108, 211), (-108, 14)), stops=(("Clockmakers' Row", 0.10), ('The Closed Playhouse', 0.28), ('Fog Canal', 0.50), ('Tallow Wharf', 0.71), ('Lantern Quarter', 0.93)),
            on="Climb up on the lamplighter's cart", off='Climb down', hello='The horse you cannot see gives a small, polite snort. Press E to climb down.', bye='Mind the step. And thank the horse!', fast=3.6, wait=10.0, seat=(0.9, 0.0, 1.75), half=(3.4, 1.0), lift=0.05, steam=False, turns=True, bell='snort',
            lamps=((-1.0, 0, 2.6),), glow=(1.0, 0.72, 0.38), crew=((('cloak', 'keeper'), 0.75, 0.0, 1.22, 90, '', 'sit', 910),))
_row = lambda i, fig=('cloak', 'keeper'): ((fig, -1.2, 0, 0.12, 90, 'crook', 'hold', i),)
BOATS = (dict(model='hol_skiff', v=235.0, z=-2.2, ends=(-125, 170), speed=0.9, crew=_row(900)), {'model': 'hol_skiff', 'v': 239.2, 'z': -2.2, 'ends': (-120, 172), 'speed': 0.7, 'from': 40.0, 'crew': _row(901, ('ghost', 'scarf'))}, {'model': 'hol_skiff', 'v': 236.8, 'z': -2.2, 'ends': (-118, 168), 'speed': 0.55, 'from': 110.0},
         dict(model='hol_barge', v=237.0, z=-2.25, ends=(-120, 160), speed=2.6, always=False, halt=70.0, sway=0.3, crew=((('cloak', 'hat'), 0.4, 0, 0.75, 90, '', 'idle', 903),)))
PARADE = dict(p=((-36, 334), (-36, 322), (-36, 316), (-36, 296), (-36, 290), (-36, 270), (-36, 264), (-36, 244), (-36, 230), (-36, 222)), tune='ghostwaltz', sparks=((.55, 1.0, .75), (1.0, .72, .4), (.6, .8, 1.0)),
              band=tuple((fig, ('horn', None, 'lute', None, 'crook', None)[i % 6], 0.8 if fig[1] == 'small' else 1.0) for i, fig in enumerate((('ghost', 'bonnet'), ('ghost', 'round'), ('ghost', 'scarf'), ('ghost', 'small'), ('cloak', 'hat'), ('ghost', 'round'), ('ghost', 'small'), ('cloak', 'shawl'), ('ghost', 'bonnet'), ('ghost', 'scarf'), ('cloak', 'keeper'), ('ghost', 'small')))))
EVENTS = (
    dict(key='bell', words='The Patient Bell strikes on the hill. The ravens answer.', long=26, rings=4), dict(key='parade', words='Music from the graveyard: the ghosts are coming down for their evening walk.', long=88),
    dict(key='fog', words='The fog comes up from the canal to look around. It means no harm.', long=60), dict(key='boat', words='Something long and quiet is gliding up the canal. The wax barge is here.', long=95, sound='chime0'),
)
EVERY = (95.0, 170.0)
WORDS = dict(splash='Splash! Somebody in the fog says "bless you". You climb out, dripping.')

CALLS = {
    'lantern': ('Fresh from last night!', 'Mind the lantern!', 'Pumpkins! I mean turnips!', 'Lovely dark today.'), 'wharf': ('Warm wax, coming through!', 'Hear that? The fog.', 'Careful, it is slippery.', 'Good evening. Or morning.'),
    'clock': ('What time is it? Ah.', 'Ten past something!', 'Tick... wait for it...', 'No hurry. None at all.'), 'stage': ('Is it open yet?', 'I heard clapping!', 'Break a leg! Gently.', 'Bravo! For later.'),
    'canal': ('Do not count the boats.', 'The fog says hello.', 'Watch the edge, dear.', 'Oh! I nearly floated through you.'), 'graves': ('Shh. They are listening.', 'Lovely stones this year.', 'Good evening, all of you.', 'Mind the carrots.'),
    'raven': ('Krah. That means welcome.', 'Hold on to your buttons.', 'Room four is humming again.', 'Evening, traveller.'), 'square': ('Keep to the lamplight!', 'Good evening to you.', 'Oh! You gave me a start.'),
}
