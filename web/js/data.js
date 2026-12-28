// CozyRings Galaxy: all content in one place.
// Games, prices and points are made-up samples for the prototype.

export const GENRES = {
  pvp:        { name: 'PvP World',       short: 'PvP',        colors: ['#c8323c', '#7a1830', '#f08a4b'], sky: ['#2a0b18', '#5c1426'], tagline: 'Duels, arenas and friendly rivals.' },
  horror:     { name: 'Horror World',    short: 'Horror',     colors: ['#4d6b4f', '#1f2b22', '#d9d2b8'], sky: ['#070c0a', '#1a2a20'], tagline: 'Lanterns, fog and things that go bump.' },
  open:       { name: 'Open World',      short: 'Open world', colors: ['#ec92c4', '#f2d34b', '#4f8a3c'], sky: ['#3b1f4f', '#c46a8f'], tagline: 'Wander anywhere. Every hill hides a story.' },
  cozy:       { name: 'Cozy Worlds',     short: 'Cozy',       colors: ['#e8a25a', '#9b5a33', '#fbe3b8'], sky: ['#24132a', '#6b3a3a'], tagline: 'Farms, bakeries and warm little towns.' },
  puzzle:     { name: 'Puzzle Nebula',   short: 'Puzzle',     colors: ['#3fb7b0', '#1d5f6b', '#f5e6a3'], sky: ['#071d26', '#14535c'], tagline: 'Fold, turn and click: the satisfying kind of stuck.' },
  platformer: { name: 'Platform Peaks',  short: 'Platformer', colors: ['#5b8def', '#28408f', '#ffd36b'], sky: ['#0d1640', '#3557b0'], tagline: 'Jump, dash, land it, do it again.' },
};

export const GAMES = [
  // PvP
  { id: 'ironbloom', title: 'Ironbloom Arena', dev: 'Two Anvils', genre: 'pvp', price: 14.99, rating: 4.6, shelf: ['fresh'], motif: 'swords',
    blurb: 'Grow armour out of flowers, then duel your friends in a greenhouse arena. Short rounds, big comebacks.' },
  { id: 'lowtide', title: 'Duel at Low Tide', dev: 'Brine Games', genre: 'pvp', price: 7.99, rating: 4.3, shelf: ['cheap'], motif: 'waves',
    blurb: 'Fencing on sandbars that vanish when the tide comes in. Every match has a timer made of water.' },
  { id: 'shardball', title: 'Shardball', dev: 'Glasshouse', genre: 'pvp', price: 0, rating: 4.1, shelf: ['cheap', 'gems'], motif: 'ball',
    blurb: 'Three-a-side football with a crystal ball that splits when you kick it too hard. Free to play.' },
  { id: 'rookruin', title: 'Rook & Ruin', dev: 'Quiet Castle', genre: 'pvp', price: 11.99, rating: 4.7, shelf: ['gems'], motif: 'tower',
    blurb: 'A chess-like tactics duel where every capture crumbles a piece of the board.' },
  // Horror
  { id: 'lantern', title: 'The Lantern Keeper', dev: 'Moth Lamp', genre: 'horror', price: 12.99, rating: 4.8, shelf: ['fresh', 'gems'], motif: 'lantern',
    blurb: 'Keep one lantern lit through a long night at a lighthouse that is not quite empty.' },
  { id: 'hollowpines', title: 'Hollow Pines Motel', dev: 'Room 9', genre: 'horror', price: 9.99, rating: 4.4, shelf: ['cheap'], motif: 'moon',
    blurb: 'Check guests in, keep the books, and never open room 9. A slow-burn horror management game.' },
  { id: 'whisper', title: 'Whisper Engine', dev: 'Static Owl', genre: 'horror', price: 16.99, rating: 4.2, shelf: ['fresh'], motif: 'eye',
    blurb: 'Fix an old radio that picks up voices from the house you are standing in.' },
  { id: 'marrow', title: 'Night Shift at Marrow St.', dev: 'Bonelight', genre: 'horror', price: 5.99, rating: 4.0, shelf: ['cheap', 'gems'], motif: 'skull',
    blurb: 'A bite-sized horror game about a corner shop, a ringing bell and customers who should not exist.' },
  // Open world
  { id: 'wildroot', title: 'Wildroot Wander', dev: 'Fern & Fox', genre: 'open', price: 19.99, rating: 4.7, shelf: ['fresh'], motif: 'hills',
    blurb: 'A hand-painted island with no map markers. Follow birdsong, find ruins, plant a garden where you camp.' },
  { id: 'saltwind', title: 'Saltwind Isles', dev: 'Paper Boat', genre: 'open', price: 17.99, rating: 4.5, shelf: ['gems'], motif: 'boat',
    blurb: 'Sail between floating islands, trade stories at every port, and chart the sea yourself.' },
  { id: 'paperskies', title: 'Under Paper Skies', dev: 'Inkwell', genre: 'open', price: 13.99, rating: 4.6, shelf: ['gems'], motif: 'sun',
    blurb: 'An open world drawn entirely in pencil. Erase a wall to walk through it, draw a bridge to cross a river.' },
  { id: 'moths', title: 'Caravan of Moths', dev: 'Dusk Road', genre: 'open', price: 8.99, rating: 4.2, shelf: ['cheap'], motif: 'moth',
    blurb: 'Lead a night caravan across a desert that only exists after sunset.' },
  // Cozy
  { id: 'teacup', title: 'Teacup Harbor', dev: 'Kettle Club', genre: 'cozy', price: 14.99, rating: 4.8, shelf: ['fresh'], motif: 'cup',
    blurb: 'Run a tiny tea shop on a harbour where the fishing boats bring you new leaves every morning.' },
  { id: 'mossymail', title: 'Mossy Mail Co.', dev: 'Snail Post', genre: 'cozy', price: 6.99, rating: 4.5, shelf: ['cheap', 'gems'], motif: 'letter',
    blurb: 'Deliver letters across a forest village on a slow and very determined snail.' },
  { id: 'ring9', title: 'Little Bakery on Ring 9', dev: 'Orbit Oven', genre: 'cozy', price: 12.99, rating: 4.6, shelf: ['fresh', 'gems'], motif: 'house',
    blurb: 'Bake bread for the crew of a space station. Every planet you pass brings new flour.' },
  { id: 'snowdrop', title: 'Snowdrop Inn', dev: 'Woolly Hat', genre: 'cozy', price: 9.99, rating: 4.4, shelf: ['cheap'], motif: 'snow',
    blurb: 'Keep a mountain inn warm through winter. Knit, cook, and listen to travellers\' stories.' },
  // Puzzle
  { id: 'foldlight', title: 'Fold the Lighthouse', dev: 'Crease', genre: 'puzzle', price: 7.99, rating: 4.7, shelf: ['gems', 'cheap'], motif: 'fold',
    blurb: 'Fold the paper world in half to line up light beams. 120 hand-made levels.' },
  { id: 'tangram', title: 'Tangram Tides', dev: 'Seven Pieces', genre: 'puzzle', price: 4.99, rating: 4.3, shelf: ['cheap'], motif: 'blocks',
    blurb: 'Build boats out of seven shapes and see if they float.' },
  { id: 'clockgarden', title: 'Clockwork Garden', dev: 'Brass Bee', genre: 'puzzle', price: 11.99, rating: 4.6, shelf: ['fresh'], motif: 'gear',
    blurb: 'Wind up mechanical flowers so they bloom in the right order.' },
  { id: 'mirrorlane', title: 'Mirrorlane', dev: 'Two Sides', genre: 'puzzle', price: 9.99, rating: 4.5, shelf: ['gems'], motif: 'mirror',
    blurb: 'Guide two characters through a street and its reflection at the same time.' },
  // Platformer
  { id: 'pipmoon', title: 'Pip & the Paper Moon', dev: 'Small Lantern', genre: 'platformer', price: 12.99, rating: 4.8, shelf: ['fresh', 'gems'], motif: 'moonhop',
    blurb: 'A tiny paper hero climbs to a moon made of folded paper. Tight jumps, gentle story.' },
  { id: 'hopcomet', title: 'Hop Hop Comet', dev: 'Bounce House', genre: 'platformer', price: 5.99, rating: 4.2, shelf: ['cheap'], motif: 'comet',
    blurb: 'Ride comets between planets. Miss one and you orbit forever (for about three seconds).' },
  { id: 'skyline', title: 'Skyline Sprint', dev: 'Rooftop', genre: 'platformer', price: 10.99, rating: 4.4, shelf: ['fresh'], motif: 'city',
    blurb: 'A speedrun platformer across a city at sunrise. Every level is one breath long.' },
  { id: 'rabbit', title: 'Rooftop Rabbit', dev: 'Carrot Cloud', genre: 'platformer', price: 0, rating: 4.1, shelf: ['cheap', 'gems'], motif: 'clouds',
    blurb: 'A free little platformer about a rabbit who delivers carrots by jumping between chimneys.' },
];

export const SHELVES = {
  fresh: { name: 'Fresh worlds', note: 'New this month and checked by a real person.' },
  gems:  { name: 'Hidden gems', note: 'Small games with big hearts that deserve more players.' },
  cheap: { name: 'Easy on the wallet', note: 'Under $10, or free.' },
};

// Points Shop
export const SHOP_STALLS = {
  seasonal:  { name: 'Seasonal Market', note: 'Halloween and Christmas collections. Seasonal items come back each year.', color: '#e06a3b' },
  decor:     { name: 'Room Décor Stall', note: 'Furniture and lights for your cozy room.', color: '#b9a4ff' },
  wallpaper: { name: 'Wallpaper Gallery', note: 'Wallpapers painted by the developers of games you love.', color: '#5b8def' },
  codes:     { name: 'Code Vault', note: 'In-game codes: skins, bonus levels and soundtracks.', color: '#3fb7b0' },
  books:     { name: 'Art Book Library', note: 'Digital art books and design notes from the studios.', color: '#c8323c' },
};

export const SHOP_ITEMS = [
  { id: 'cauldron', name: 'Bubbling cauldron', pts: 900, stall: 'seasonal', icon: 'cauldron', from: 'hollowpines', season: 'Halloween' },
  { id: 'crystal', name: 'Crystal ball', pts: 600, stall: 'seasonal', icon: 'crystal', from: 'whisper', season: 'Halloween' },
  { id: 'ghost', name: 'Ghost plushie', pts: 300, stall: 'seasonal', icon: 'ghost', from: 'marrow', season: 'Halloween' },
  { id: 'candy', name: 'Candy bowl', pts: 250, stall: 'seasonal', icon: 'candy', from: 'lantern', season: 'Halloween' },
  { id: 'globe', name: 'Snow globe', pts: 450, stall: 'seasonal', icon: 'globe', from: 'snowdrop', season: 'December' },
  { id: 'cocoa', name: 'Hot cocoa', pts: 150, stall: 'seasonal', icon: 'cocoa', from: 'teacup', season: 'December' },
  { id: 'lamp', name: 'Moon lamp', pts: 350, stall: 'decor', icon: 'lamp', from: 'pipmoon' },
  { id: 'plant', name: 'Window fern', pts: 200, stall: 'decor', icon: 'plant', from: 'wildroot' },
  { id: 'rug', name: 'Ringed-planet rug', pts: 500, stall: 'decor', icon: 'rug', from: 'ring9' },
  { id: 'gramophone', name: 'Lo-fi record player', pts: 700, stall: 'decor', icon: 'record', from: 'skyline' },
  { id: 'wp-isles', name: 'Saltwind sunset', pts: 180, stall: 'wallpaper', icon: 'wallpaper', from: 'saltwind', tint: '#f08a4b' },
  { id: 'wp-pines', name: 'Hollow Pines at night', pts: 180, stall: 'wallpaper', icon: 'wallpaper', from: 'hollowpines', tint: '#4d6b4f' },
  { id: 'wp-paper', name: 'Paper sky', pts: 220, stall: 'wallpaper', icon: 'wallpaper', from: 'paperskies', tint: '#ec92c4' },
  { id: 'code-skin', name: 'Golden armour skin', pts: 400, stall: 'codes', icon: 'key', from: 'ironbloom' },
  { id: 'code-level', name: 'Bonus level: Ring 10', pts: 350, stall: 'codes', icon: 'key', from: 'ring9' },
  { id: 'code-ost', name: 'Soundtrack download', pts: 300, stall: 'codes', icon: 'key', from: 'teacup' },
  { id: 'book-lantern', name: 'The Lantern Keeper art book', pts: 650, stall: 'books', icon: 'book', from: 'lantern' },
  { id: 'book-fold', name: 'Folding notes (design PDF)', pts: 400, stall: 'books', icon: 'book', from: 'foldlight' },
];

export const TIERS = [
  { name: 'Bronze', at: 0 }, { name: 'Silver', at: 1500 }, { name: 'Gold', at: 4000 }, { name: 'Platinum', at: 9000 },
];

// Developers' Moon: everything from the current website.
export const DEV_TOOLS = [
  { id: 'campfire', name: 'Dev Campfire', group: 'Learn', url: 'https://cozyrings.com/wisdom.html', icon: 'fire',
    text: 'Real advice and talks from the devs behind Celeste, Stardew Valley and more.' },
  { id: 'academy', name: 'Creator Academy', group: 'Learn', url: 'https://cozyrings.com/academy.html', icon: 'cap',
    text: 'Skill paths for 12 disciplines, from game design to marketing.' },
  { id: 'engines', name: 'Engine Hub', group: 'Learn', url: 'https://cozyrings.com/engines.html', icon: 'gear',
    text: '14 engines compared, plus a quiz that picks the right one for your game.' },
  { id: 'treasury', name: 'Dev Treasury', group: 'Learn', url: 'https://cozyrings.com/finance.html', icon: 'coin',
    text: 'Game grants and investors, and simple calculators for your budget.' },
  { id: 'assets', name: 'Asset Library', group: 'Create', url: 'https://cozyrings.com/assets.html', icon: 'brush',
    text: 'Generate characters, tiles, items and backgrounds in 6 art styles, with animations. Download PNGs or a whole pack.' },
  { id: 'music', name: 'Soundtrack Arcade', group: 'Create', url: 'https://cozyrings.com/music.html', icon: 'note',
    text: 'Original, loop-ready music in 10 genres, a stem mixer and a sound-effect lab. Download WAV files for free.' },
  { id: 'inspiration', name: 'Inspiration Room', group: 'Create', url: 'https://cozyrings.com/inspiration.html', icon: 'bulb',
    text: 'Pull the lever for a game idea, then pin it to your board.' },
  { id: 'juice', name: 'Juice Lab', group: 'Create', url: 'https://cozyrings.com/juice.html', icon: 'drop',
    text: 'Make hits punch and jumps feel great: step-by-step game feel recipes with live demos and code.' },
  { id: 'studio', name: 'CozyRings Studio', group: 'Sell', url: 'https://cozyrings.com/app.html', icon: 'chart',
    text: 'Launch your game in 4 steps, then see what players do with it in plain words: funnel, Game Match results, reviews and crashes. 85% of every sale is planned for the developer.' },
  { id: 'discord', name: 'Dev Discord', group: 'Community', url: 'https://discord.gg/CTx39WaHh', icon: 'chat',
    text: 'Share projects, post dev logs, get feedback, find collaborators and join community challenges.' },
];

export const QUESTS = [
  { id: 'swipe5', text: 'Swipe 5 games in Game Match', pts: 50, goal: 5 },
  { id: 'visit4', text: 'Visit 4 planets', pts: 40, goal: 4 },
  { id: 'firstgame', text: 'Add your first game to the library', pts: 100, goal: 1 },
  { id: 'firstitem', text: 'Buy an item in the Points Shop', pts: 60, goal: 1 },
];

// Planets of the galaxy. kind: genre | discovery | shop | home | dev
export const PLANETS = [
  { id: 'home', kind: 'home', name: 'Home', radius: 3.2, pos: [0, 0, 0], colors: ['#8f76e8', '#4b3596', '#f2c14e'], sky: ['#160a2a', '#3c2470'],
    tagline: 'Your cozy room, your games and your rank.', ring: true, beanie: true },
  { id: 'discovery', kind: 'discovery', name: 'Discovery', radius: 2.4, pos: [11, 1.5, -6], colors: ['#6b5bd6', '#2c2470', '#ffd36b'], sky: ['#0b0a2e', '#3a2b8c'],
    tagline: 'Game Match, the catalog and other ways to find your next favourite.', ring: true },
  { id: 'shop', kind: 'shop', name: 'Points Shop', radius: 2.3, pos: [-11, -1, -7], colors: ['#f0b43c', '#9a5a1a', '#c8323c'], sky: ['#1d0f1a', '#6a3a1c'],
    tagline: 'Spend the points you earn on items made by developers.', ring: false },
  { id: 'pvp', kind: 'genre', genre: 'pvp', radius: 1.9, pos: [18, -2, 6], sticker: 'pvp-sword' },
  { id: 'horror', kind: 'genre', genre: 'horror', radius: 1.9, pos: [7, 3, 16], sticker: 'horror-planet' },
  { id: 'open', kind: 'genre', genre: 'open', radius: 2.1, pos: [-8, 2.5, 16], sticker: 'open-world' },
  { id: 'cozy', kind: 'genre', genre: 'cozy', radius: 1.8, pos: [-19, -1.5, 5], doodle: 'house' },
  { id: 'puzzle', kind: 'genre', genre: 'puzzle', radius: 1.7, pos: [-4, -3, -17], doodle: 'blocks' },
  { id: 'platformer', kind: 'genre', genre: 'platformer', radius: 1.8, pos: [5, 4, -18], doodle: 'clouds' },
  { id: 'dev', kind: 'dev', name: "Developers' Moon", radius: 1.4, pos: [22, 5, -10], colors: ['#9fb4c7', '#4a5d70', '#f2c14e'], sky: ['#0a1320', '#26405a'],
    tagline: 'Free tools, real advice and the community for indie developers.', ring: false },
];

PLANETS.forEach(p => {
  if (p.kind === 'genre') {
    const g = GENRES[p.genre];
    Object.assign(p, { name: g.name, colors: g.colors, sky: g.sky, tagline: g.tagline });
  }
});
