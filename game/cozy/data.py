"""All game content: planets, games, Points Shop, developer tools.
Games, prices and points are made-up samples for this prototype."""

GENRES = {
    'pvp': ('PvP', 'Duels, arenas and friendly rivals.'),
    'horror': ('Horror', 'Lanterns, fog and things that go bump.'),
    'open': ('Open world', 'Wander anywhere. Every hill hides a story.'),
    'cozy': ('Cozy', 'Farms, bakeries and warm little towns.'),
    'puzzle': ('Puzzle', 'Fold, turn and click: the satisfying kind of stuck.'),
    'platformer': ('Platformer', 'Jump, dash, land it, do it again.'),
}

# the place to walk into on each genre planet: (name, line under the name)
HALLS = {
    'horror': ('The Abandoned House', 'Creaky floors, candlelight and dust sheets'),
    'pvp': ('The Duel Hall', 'Braziers, banners and a sword in the stone'),
    'open': ("The Explorer's Lodge", 'Maps, a globe and a window on the hills'),
    'cozy': ('The Kettle Tea House', 'Tea, jars of leaves and string lights'),
    'puzzle': ('The Lightworks', 'Gears, stars and a cube that never sits still'),
    'platformer': ('The Jump School', 'Floating platforms, springs and coins'),
    'shop': ('The Star Shop', "Astra's shop of ships, cabin treasures and shiny things"),
}

# what the big building on each genre planet opens into
CITY_NAMES = {'horror': 'Hollow Town', 'pvp': 'Ironhold', 'open': 'The Wildlands', 'cozy': 'Kettleton', 'puzzle': 'Prism City', 'platformer': 'Bounce Town'}

GAMES = [
    # id, title, studio, genre, price, rating, blurb
    ('ironbloom', 'Ironbloom Arena', 'Two Anvils', 'pvp', 14.99, 4.6, 'Grow armour out of flowers, then duel your friends in a greenhouse arena.'),
    ('lowtide', 'Duel at Low Tide', 'Brine Games', 'pvp', 7.99, 4.3, 'Fencing on sandbars that vanish when the tide comes in.'),
    ('shardball', 'Shardball', 'Glasshouse', 'pvp', 0.0, 4.1, 'Three-a-side football with a crystal ball that splits when you kick it too hard.'),
    ('rookruin', 'Rook & Ruin', 'Quiet Castle', 'pvp', 11.99, 4.7, 'A tactics duel where every capture crumbles a piece of the board.'),
    ('lantern', 'The Lantern Keeper', 'Moth Lamp', 'horror', 12.99, 4.8, 'Keep one lantern lit through a long night at a lighthouse that is not quite empty.'),
    ('hollowpines', 'Hollow Pines Motel', 'Room 9', 'horror', 9.99, 4.4, 'Check guests in, keep the books, and never open room 9.'),
    ('whisper', 'Whisper Engine', 'Static Owl', 'horror', 16.99, 4.2, 'Fix an old radio that picks up voices from the house you are standing in.'),
    ('marrow', 'Night Shift at Marrow St.', 'Bonelight', 'horror', 5.99, 4.0, 'A corner shop, a ringing bell and customers who should not exist.'),
    ('wildroot', 'Wildroot Wander', 'Fern & Fox', 'open', 19.99, 4.7, 'An island with no map markers. Follow birdsong, find ruins, plant a garden.'),
    ('saltwind', 'Saltwind Isles', 'Paper Boat', 'open', 17.99, 4.5, 'Sail between floating islands and chart the sea yourself.'),
    ('paperskies', 'Under Paper Skies', 'Inkwell', 'open', 13.99, 4.6, 'An open world drawn in pencil. Erase a wall to walk through it.'),
    ('moths', 'Caravan of Moths', 'Dusk Road', 'open', 8.99, 4.2, 'Lead a night caravan across a desert that only exists after sunset.'),
    ('teacup', 'Teacup Harbor', 'Kettle Club', 'cozy', 14.99, 4.8, 'Run a tiny tea shop on a harbour where boats bring new leaves every morning.'),
    ('mossymail', 'Mossy Mail Co.', 'Snail Post', 'cozy', 6.99, 4.5, 'Deliver letters across a forest village on a slow, determined snail.'),
    ('ring9', 'Little Bakery on Ring 9', 'Orbit Oven', 'cozy', 12.99, 4.6, 'Bake bread for a space station crew. Every planet brings new flour.'),
    ('snowdrop', 'Snowdrop Inn', 'Woolly Hat', 'cozy', 9.99, 4.4, 'Keep a mountain inn warm through winter. Knit, cook, listen.'),
    ('foldlight', 'Fold the Lighthouse', 'Crease', 'puzzle', 7.99, 4.7, 'Fold the paper world in half to line up light beams.'),
    ('tangram', 'Tangram Tides', 'Seven Pieces', 'puzzle', 4.99, 4.3, 'Build boats out of seven shapes and see if they float.'),
    ('clockgarden', 'Clockwork Garden', 'Brass Bee', 'puzzle', 11.99, 4.6, 'Wind up mechanical flowers so they bloom in the right order.'),
    ('mirrorlane', 'Mirrorlane', 'Two Sides', 'puzzle', 9.99, 4.5, 'Guide two characters through a street and its reflection at once.'),
    ('pipmoon', 'Pip & the Paper Moon', 'Small Lantern', 'platformer', 12.99, 4.8, 'A tiny paper hero climbs to a moon made of folded paper.'),
    ('hopcomet', 'Hop Hop Comet', 'Bounce House', 'platformer', 5.99, 4.2, 'Ride comets between planets. Miss one and you orbit forever.'),
    ('skyline', 'Skyline Sprint', 'Rooftop', 'platformer', 10.99, 4.4, 'A speedrun across a city at sunrise. Every level is one breath long.'),
    ('rabbit', 'Rooftop Rabbit', 'Carrot Cloud', 'platformer', 0.0, 4.1, 'A rabbit delivers carrots by jumping between chimneys.'),
]
GAME = {g[0]: dict(id=g[0], title=g[1], studio=g[2], genre=g[3], price=g[4], rating=g[5], blurb=g[6]) for g in GAMES}

SHOP_STALLS = [
    ('seasonal', 'Seasonal Market', 'Halloween and Christmas collections.'),
    ('decor', 'Cabin Decor', 'Lamps, rugs and plants for your cabin.'),
    ('wallpaper', 'Wallpaper Gallery', 'Paintings by the developers of games you love.'),
    ('codes', 'Code Vault', 'In-game codes: skins, bonus levels and soundtracks.'),
    ('books', 'Art Book Library', 'Digital art books and design notes.'),
]
SHOP_ITEMS = [
    ('cauldron', 'Bubbling cauldron', 900, 'seasonal', 'hollowpines'), ('crystal', 'Crystal ball', 600, 'seasonal', 'whisper'),
    ('ghost', 'Ghost plushie', 300, 'seasonal', 'marrow'), ('globe', 'Snow globe', 450, 'seasonal', 'snowdrop'),
    ('cocoa', 'Hot cocoa set', 150, 'seasonal', 'teacup'),
    ('lamp', 'Moon lamp', 350, 'decor', 'pipmoon'), ('fern', 'Window fern', 200, 'decor', 'wildroot'),
    ('rug', 'Ringed-planet rug', 500, 'decor', 'ring9'), ('record', 'Lo-fi record player', 700, 'decor', 'skyline'),
    ('wp-isles', 'Saltwind sunset', 180, 'wallpaper', 'saltwind'), ('wp-pines', 'Hollow Pines at night', 180, 'wallpaper', 'hollowpines'),
    ('wp-paper', 'Paper sky', 220, 'wallpaper', 'paperskies'),
    ('code-skin', 'Golden armour skin', 400, 'codes', 'ironbloom'), ('code-level', 'Bonus level: Ring 10', 350, 'codes', 'ring9'),
    ('code-ost', 'Soundtrack download', 300, 'codes', 'teacup'),
    ('book-lantern', 'The Lantern Keeper art book', 650, 'books', 'lantern'), ('book-fold', 'Folding notes (design PDF)', 400, 'books', 'foldlight'),
]
TIERS = [('Bronze', 0), ('Silver', 1500), ('Gold', 4000), ('Platinum', 9000)]

DEV_TOOLS = [
    ('Dev Campfire', 'Real advice and talks from devs who shipped.', 'https://cozyrings.com/wisdom.html'),
    ('Creator Academy', 'Skill paths for 12 disciplines.', 'https://cozyrings.com/academy.html'),
    ('Engine Hub', '14 engines compared, plus a quiz.', 'https://cozyrings.com/engines.html'),
    ('Dev Treasury', 'Grants, investors and budget calculators.', 'https://cozyrings.com/finance.html'),
    ('Asset Library', 'Free characters, tiles and backgrounds.', 'https://cozyrings.com/assets.html'),
    ('Soundtrack Arcade', 'Free loop-ready music and sound effects.', 'https://cozyrings.com/music.html'),
    ('Inspiration Room', 'Pull the lever for a game idea.', 'https://cozyrings.com/inspiration.html'),
    ('Juice Lab', 'Game-feel recipes with live demos.', 'https://cozyrings.com/juice.html'),
    ('IndieVerse Studio', 'Launch your game and see what players do.', 'https://cozyrings.com/app.html'),
    ('Dev Discord', 'Share projects and get feedback.', 'https://discord.gg/CTx39WaHh'),
]

def c(h):
    h = h.lstrip('#'); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255)

# Planets. pos is in world units (Z up); sun at the origin.
# ground: (low, high, rock, accent) colours; sky: (zenith, horizon); atmo: halo colour
PLANETS = [
    dict(id='hearth', kind='home', name='Hearth', title='Home', radius=34, pos=(0, 300, 10), seed=3,
         ground=('#4b6a3c', '#93a862', '#7c6a58', '#e8b44e'), sky=('#5683c0', '#f2c28e'), atmo='#a6c6ec', fog=0.010, amp=0.063,
         blurb='Your cabin, your games, your rank.'),
    dict(id='lumen', kind='discovery', name='Lumen', title='Discovery', radius=30, pos=(250, 170, -20), seed=7,
         ground=('#3a376a', '#6c62b2', '#2e2a4c', '#8ee4e0'), sky=('#2e2666', '#c49ad6'), atmo='#b6a8f2', fog=0.012, amp=0.084,
         blurb='Game Match, the catalog and other ways to find your next favourite.'),
    dict(id='bazaar', kind='shop', name='Bazaar', title='Points Shop', radius=32, pos=(-260, 160, 30), seed=11,
         ground=('#bf935c', '#e2c288', '#9a6e4a', '#c4503e'), sky=('#c98a58', '#fbe0b0'), atmo='#f6cf98', fog=0.009, amp=0.049,
         blurb='Spend the points you earn on items made by developers.'),
    dict(id='ironpeak', kind='genre', genre='pvp', name='Ironpeak', title='PvP World', radius=27, pos=(430, -60, 40), seed=21,
         ground=('#7e3a2e', '#b26446', '#4a302c', '#e89a5e'), sky=('#5e2632', '#e89a6a'), atmo='#f0987a', fog=0.011, amp=0.112,
         blurb='Duels, arenas and friendly rivals.'),
    dict(id='hollowmoon', kind='genre', genre='horror', name='Hollowmoon', title='Horror World', radius=28, pos=(220, -330, -30), seed=31,
         ground=('#26352c', '#4a6250', '#363640', '#c8eca4'), sky=('#121e1c', '#3c5c50'), atmo='#86bf96', fog=0.035, amp=0.070,
         blurb='Lanterns, fog and things that go bump.'),
    dict(id='bloomfall', kind='genre', genre='open', name='Bloomfall', title='Open World', radius=36, pos=(-150, -380, 0), seed=41,
         ground=('#5a8644', '#a2bc6c', '#8c7c6c', '#e69cc2'), sky=('#74a6d6', '#fbd4de'), atmo='#f6b8d6', fog=0.008, amp=0.077,
         blurb='Wander anywhere. Every hill hides a story.'),
    dict(id='kettle', kind='genre', genre='cozy', name='Kettle', title='Cozy Worlds', radius=26, pos=(-440, -90, -40), seed=51,
         ground=('#8a5c34', '#c8924e', '#6e5040', '#f4d48c'), sky=('#c07a54', '#f8d8a8'), atmo='#f4b47a', fog=0.012, amp=0.056,
         blurb='Farms, bakeries and warm little towns.'),
    dict(id='tessera', kind='genre', genre='puzzle', name='Tessera', title='Puzzle Nebula', radius=25, pos=(-330, 330, 60), seed=61,
         ground=('#285e66', '#4ea29c', '#2c4a52', '#eee0a6'), sky=('#1e5560', '#bde4d8'), atmo='#8ee0d4', fog=0.010, amp=0.042,
         blurb='Fold, turn and click: the satisfying kind of stuck.'),
    dict(id='skyhop', kind='genre', genre='platformer', name='Skyhop', title='Platform Peaks', radius=27, pos=(360, 380, 70), seed=71,
         ground=('#46784a', '#8cba6c', '#706e7a', '#f6cc6e'), sky=('#4a80d0', '#d4e6f8'), atmo='#acccf2', fog=0.008, amp=0.091,
         blurb='Jump, dash, land it, do it again.'),
]
PLANET = {p['id']: p for p in PLANETS}
