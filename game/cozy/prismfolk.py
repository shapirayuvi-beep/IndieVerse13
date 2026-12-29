"""The people of Prism City (stage C3 of the living cities): who they are, where they stand and every line they say. Data only; townsfolk.py brings them to life.
How the lists are written is told at the top of kettlefolk.py. Prism City is clever and gentle: robots who are learning to be people, and people who like them that way."""

NAVY, SLATE, VIOLET, TEAL, AMBER, ROSE, IVORY, STEEL = (.16, .20, .32), (.28, .32, .40), (.36, .28, .52), (.18, .40, .44), (.66, .44, .20), (.58, .32, .42), (.66, .64, .58), (.42, .46, .52)

PEOPLE = (
    # ------------------------------------------------ behind the doors
    dict(name='Filament', job='who makes light by hand', fig=('robot', 'lamp'), dye=(AMBER, IVORY), tools='crystal', clip='polish', **{'in': 'lightworks'}, spot=(2.4, 6.8, -30), lines=(
        "Light is shy. You have to hold a mirror for it and look the other way.",
        "Every lamp in Prism City was born on this bench. I still know their names. That one is Gerald.",
        "Wattson counts the light in jars. I tell him it is not jam. He says: not yet.",
        "Turn the mirrors until the beam finds the crystal. It always wants to. It only needs asking.",
        "Iris in the Undercity grinds my lenses. She has never once cut a corner. Lenses have none.")),
    dict(name='Wattson', job='who keeps light in jars', fig=('maker', 'mole'), dye=(NAVY, AMBER), tools='basket', clip='polish', **{'in': 'lightworks'}, spot=(-2.8, 4.4, 40), lines=(
        "Morning light, evening light, light from a birthday. Do not open the birthday.",
        "I live under the ground and I sell light. My mother calls it a phase.",
        "Filament talks to the lamps. I only listen to them. They hum in B flat.",
        "One jar is empty. That is where I keep the dark. Somebody has to.")),
    dict(name='Miss Pane', job='librarian of the glass library', fig=('traveller', 'owl'), dye=(TEAL, IVORY), tools='book', clip='read', **{'in': 'glasslib'}, spot=(-2.6, 6.4, 30), lines=(
        "Our books are made of glass, so please think lightly.",
        "Archivist Mox keeps the list. I keep the books. We meet on Thursdays to disagree.",
        "Hold a page against the lamp and the picture falls on the wall. Choose one, go on.",
        "The best book here is quite empty. It is a book about windows.",
        "Folio reads so fast that he arrives at the end before the hero does.")),
    dict(name='Folio', job='a robot who reads', fig=('robot', 'square'), dye=(VIOLET, STEEL), tools='book', clip='read', **{'in': 'glasslib'}, spot=(3.0, 4.2, -40), lines=(
        "I have read nine thousand books. In all of them somebody could simply have asked.",
        "I do not cry at sad endings. I leak a little oil. It is different.",
        "Bit asked me for a book with small words. I read him the word 'and' for an hour. He loved it.",
        "Page forty. It is always page forty where the rain begins.")),
    dict(name='Doctor Solder', job='who mends robots', fig=('maker', 'hog'), dye=(IVORY, ROSE), tools='hammer', clip='talk', **{'in': 'clinic'}, spot=(1.8, 6.6, -20), lines=(
        "Say 'aaah'. Say 'beep'. Very good. You are a person. It happens.",
        "Most robots come to me because something rattles. Mostly it is a wish.",
        "Rusty is as healthy as a hammer. He comes for the waiting room.",
        "Three wires, three sockets. Match the colours and somebody wakes up smiling. Would you?",
        "I ordered a spare heart from Mainspring at the Clock Core. It ticks. That is fine. Everybody's does.")),
    dict(name='Rusty', job='a patient patient', fig=('robot', 'round'), dye=((.52, .30, .20), STEEL), tools='cup', clip='sit', **{'in': 'clinic'}, spot=(-2.8, 5.0, 50), lines=(
        "I am not ill. I am waiting to be ill. It is so nice in here.",
        "Doctor Solder tightened my knee and now I can dance. I could not dance before either, but now it is my own fault.",
        "My left ear picks up the radio from the Shell. Mezzo sings very well in there.",
        "They asked me where it hurts. I said: Tuesdays.")),
    dict(name='Pixel', job='who holds all the records', fig=('critter', 'mouse'), size=.9, dye=(ROSE, NAVY), tools='', clip='wave', **{'in': 'arcade'}, spot=(2.8, 5.2, -40), lines=(
        "I hold every record here except one. One! It says HILDA and it is from before I was born.",
        "Watch the lights, then play them back. Red is not faster. It only looks faster.",
        "I paid for this whole machine with one coin. It took four years.",
        "Snooze at the capsule hotel plays in his sleep. He is better asleep.")),
    dict(name='Hilda High', job='who is 71 and unbeaten', fig=('traveller', 'badger'), dye=(VIOLET, AMBER), tools='cup', clip='idle', **{'in': 'arcade'}, spot=(-2.8, 6.6, 30), lines=(
        "The little mouse wants my record. She may have it. When she can take it.",
        "The trick, dear, is to breathe out on the blue one.",
        "I used to repair the Great Cube. Then I came in here out of the rain. That was a Wednesday.",
        "Chef Udo brings me noodles at midnight. He says it is on the way. It is not on the way.")),
    dict(name='Chef Udo', job='who cooks one endless noodle', fig=('maker', 'frog'), dye=(IVORY, ROSE), tools='spoon bowl', clip='stir', **{'in': 'noodle'}, spot=(0.0, 7.7, 0), lines=(
        "There is only one noodle. It is very long. I have never seen the other end.",
        "Hot, hotter, or 'tell my family'? Most people choose hot.",
        "Slurp cannot eat. He orders every day. I give him the steam, he gives me compliments.",
        "Hilda High eats like she plays. No mistakes.",
        "Throw your spices in when the pot sings. Not before. It is a proud pot.")),
    dict(name='Slurp', job='who only comes for the steam', fig=('robot', 'bell'), dye=(TEAL, AMBER), tools='bowl', clip='polish', **{'in': 'noodle'}, spot=(-2.9, 3.6, 50), lines=(
        "I have no mouth. I have opinions. The broth is excellent.",
        "Steam number four has notes of lemon and a little thunder.",
        "Chef Udo says the noodle has another end. I believe it is in the Undercity.",
        "My windows are fogged up. This is the best part of my day.")),
    dict(name='Madam Perhaps', job='who answers with questions', fig=('cloak', 'patches'), dye=(VIOLET, AMBER), tools='crystal', clip='polish', **{'in': 'riddle'}, spot=(1.8, 7.0, -20), lines=(
        "Am I the riddle maker's sister? Would you believe me if I said so?",
        "Four doors, three of them lie. Or is it the other way round? Shall we find out?",
        "What has windows and no house? Do you want a hint, or do you want to be happy?",
        "Therefore, here, is my husband. Do you see why nobody comes to dinner twice?",
        "Professor Quill writes them. I live in them. Which of us is right?")),
    dict(name='Therefore', job='who always finishes the thought', fig=('traveller', 'ram'), dye=(SLATE, IVORY), tools='book', clip='read', **{'in': 'riddle'}, spot=(-2.8, 4.4, 40), lines=(
        "You came in by the door. Therefore, there is a door. We are making progress.",
        "My wife asks. I conclude. We have been married for forty-one questions.",
        "The answer is usually 'a shadow', 'a river' or 'your name'. Try those first.",
        "It is raining. You are dry. Therefore, you are clever, or it is not raining.")),
    dict(name='Contour', job='who draws maps', fig=('maker', 'tortoise'), dye=(TEAL, IVORY), tools='brush palette', clip='stir', **{'in': 'carto'}, spot=(2.0, 6.4, -30), lines=(
        "Vela walks the streets and I draw them. She is always one street ahead.",
        "This map is so good that people have moved into it.",
        "North is up. Unless you are the Great Cube. Then north is a matter of taste.",
        "I left a white spot on every map. One must have somewhere to go.",
        "Little Legend draws the small pictures at the side. That dragon is really a drain.")),
    dict(name='Little Legend', job='who draws the small pictures', fig=('critter', 'rabbit'), size=.85, dye=(AMBER, NAVY), tools='brush', clip='stir', **{'in': 'carto'}, spot=(-2.8, 4.2, 40), lines=(
        "A star means nice. Two stars mean very nice. A small boot means I fell there.",
        "I put you on the map just now. You are the dot. Hold still.",
        "Contour says there is no dragon in the Undercity. Then who is so warm down there?",
        "I know a short cut to the Observatory. It is longer, but it is short in the middle.")),
    dict(name='Mainspring', job='who winds the clock core', fig=('robot', 'bell'), dye=((.56, .42, .20), STEEL), tools='hammer', clip='hammer', **{'in': 'clockcore'}, spot=(2.4, 6.4, -30), lines=(
        "Every light in the city blinks to this beat. Hold your hand on the rail. There. That is the city.",
        "I am wound once a year, on my birthday. It tickles.",
        "Set the wheels in, big ones first, and the core will say thank you. It says it with its whole body.",
        "Gearwin keeps the Cube turning. I keep Gearwin on time. Nobody keeps me. I am quite tidy.",
        "Tock is my apprentice. He is early. For everything. For yesterday, once.")),
    dict(name='Tock', job='who is always early', fig=('maker', 'squirrel'), dye=(ROSE, AMBER), tools='', clip='wave', **{'in': 'clockcore'}, spot=(-2.7, 4.2, 40), lines=(
        "Goodbye! Oh. You have only just come in. Hello!",
        "I have already had tomorrow's breakfast. It was good. You will like it.",
        "Mainspring says patience is a wheel. I say, how fast does it go?",
        "The light tram leaves in four minutes. I ran after it five minutes ago.")),
    dict(name='Orrery Vane', job='keeper of the great eye', fig=('cloak', 'shawl'), dye=(NAVY, AMBER), tools='', clip='idle', **{'in': 'observatory'}, spot=(2.6, 8.2, -30), lines=(
        "Hush. The stars are not far away. They are only small on purpose.",
        "Turn the wheel and the eye turns. Find me three stars that make a kite. I lost it when I was nine.",
        "Down there everybody looks at the lights. Up here we look at what the lights are for.",
        "Comet Kit found a new star last week. He called it Bernard. The books have to be changed now.",
        "On clear nights I can see Kettleton's chimneys. They look like somebody thinking.")),
    dict(name='Comet Kit', job='who finds new stars', fig=('critter', 'fox'), size=.9, dye=(VIOLET, IVORY), tools='book', clip='read', **{'in': 'observatory'}, spot=(-3.4, 5.4, 40), lines=(
        "I have found eleven stars and one very high lamp.",
        "Bernard is the small one, left of nothing, above the chimney. Say hello to Bernard.",
        "Orrery says do not point at the stars. They get shy. So I nod.",
        "Pip and Pop on the terrace want to buy a star. I told them, first come and look at it.")),
    dict(name='Overtone', job='who plays the lights', fig=('robot', 'lamp'), dye=(ROSE, VIOLET), tools='', clip='play', **{'in': 'musiclab'}, spot=(1.8, 7.2, -10), lines=(
        "This song is blue with a green chorus. Can you hear the green?",
        "Step on the floor stones and they sing. Four in a row and they sing back.",
        "Mezzo writes the words. I write what is between the words. It is mostly bass.",
        "I once played a chord so deep that Dredge knocked on the ceiling. Which is our floor.")),
    dict(name='Mezzo', job='who sings on the radio', fig=('maker', 'cat'), dye=(NAVY, ROSE), tools='book', clip='talk', **{'in': 'musiclab'}, spot=(-3.0, 5.0, 40), lines=(
        "I sing at six, at nine, and in the bath. The bath one is the best.",
        "Rusty at the clinic hears me in his left ear. I say good night to him every evening.",
        "What rhymes with 'prism'? Do not say 'rhythm'. I have been there.",
        "The swans on the pond keep the beat. The third swan is a little late. We love him.")),
    dict(name='Iris Focal', job='who grinds lenses', fig=('maker', 'goose'), dye=(STEEL, TEAL), tools='crystal', clip='polish', **{'in': 'lens'}, spot=(1.8, 6.8, -20), lines=(
        "Too little and the world is a smudge. Too much and there is a hole in it. Stop in the middle.",
        "Orrery Vane's great eye is mine. It took two years and one very quiet afternoon.",
        "Blur is my best customer. He has never seen me clearly. He says I look like a kind cloud.",
        "I made glasses for the Great Cube once. It gave them back. It prefers mystery.",
        "These warm windows down here are my lenses too. The boiler looks out through them.")),
    dict(name='Blur', job='who is trying on glasses', fig=('critter', 'bear'), dye=(SLATE, AMBER), tools='', clip='wave', **{'in': 'lens'}, spot=(-2.8, 4.2, 40), lines=(
        "Good evening, madam! Or sir. Or hat stand.",
        "With these ones, everything is green. With these ones, everything is Tuesday.",
        "I waved at somebody for ten minutes. It was a pipe. We are friends now.",
        "Iris says the last pair will be the right pair. I am saving it.")),
    dict(name='Nightcap', job='who tucks the city in', fig=('cloak', 'keeper'), dye=(VIOLET, IVORY), tools='book', clip='read', **{'in': 'capsule'}, spot=(2.4, 6.6, -30), lines=(
        "Shh. Twelve guests, eleven of them asleep. The twelfth is counting robots.",
        "Every capsule has its own dream. Number seven is the sea. Number three is mostly soup.",
        "Lie down for a moment. It costs nothing, and the ceiling is very well written.",
        "Snooze came to repair the lamp in number five. That was in spring.")),
    dict(name='Snooze', job='who only sat down for a moment', fig=('robot', 'round'), dye=(NAVY, ROSE), tools='', clip='sit', **{'in': 'capsule'}, spot=(-2.8, 4.6, 50), lines=(
        "I am not asleep. I am updating. Four per cent. Four per cent. Four per cent.",
        "Is the lamp in number five fixed? Oh, good. Who did that? Me? Good.",
        "I dreamt I was a toaster. It was so warm. Do not tell Doctor Solder.",
        "Zzz... high score... zzz... sorry, Pixel... zzz.")),
    # ------------------------------------------------ out of doors
    dict(name='Neon Nell', job='who bends light into letters', fig=('traveller', 'otter'), dye=(ROSE, NAVY), tools='brush', clip='stir', at=(-139.4, 57.0), face=60, lines=(
        "That sign used to say OPEN. Now it says PEN. I sell pens now.",
        "Bend it slowly, and think of something nice. You can read in a letter what you were thinking.",
        "Filament makes white light. I teach it manners.",
        "Under the dome at midnight, all the signs go quiet for one minute. It is like snow.")),
    dict(name='Coin Clark', job='who looks for lost coins', fig=('robot', 'square'), dye=(AMBER, SLATE), tools='broom', clip='sweep', at=(-149.6, 24.0), face=80, lines=(
        "Lost coins found: 4,112. Owners found: 3. All three were Pixel.",
        "People look up in the arcades. Therefore I look down. We make one good look together.",
        "One of these coins is from a city that does not exist yet. I keep it warm.",
        "Therefore at the riddle house taught me that word. Therefore.")),
    dict(name='Auntie Ohm', job='who sells warm batteries', fig=('maker', 'pig'), dye=(TEAL, ROSE), tools='basket', clip='talk', at=(-120.0, 63.4), face=0, lines=(
        "Batteries! Warm ones, slow ones, ones that have been told a story!",
        "Unit Seven buys two every morning, one for him, one for a friend he has not met yet.",
        "My batteries last a year. Or one good dance.",
        "A flat one? Hold it in your hands and hum. No, really. Overtone taught me.")),
    dict(name='Foreman Brace', job='who loves a good bolt', fig=('traveller', 'badger'), dye=(AMBER, NAVY), tools='hammer', clip='hammer', at=(-151.0, 154.0), face=30, lines=(
        "Hear that? No? Good. That is a machine that is happy.",
        "Every robot in Prism City took their first step on this yard. Most of them their second one as well.",
        "Spark-Annie wants the presses to go faster. I want lunch. We are both right.",
        "The Clock Core has nine hundred wheels and one spare. We are all a little in love with the spare.")),
    dict(name='Spark-Annie', job='who tests everything twice', fig=('critter', 'mouse'), dye=(TEAL, AMBER), tools='rod', clip='hold', at=(-140.6, 176.4), face=-60, lines=(
        "It works! Again! It works! Now I am worried.",
        "I tested the walkway by jumping on it. Then I tested the jump.",
        "Foreman Brace talks to the bolts. The bolts talk to me. We keep it from him.",
        "Three new robots woke up today. The first thing they said was 'already?'")),
    dict(name='Fern Lightly', job='gardener of things that glow', fig=('critter', 'rabbit'), dye=((.30, .46, .34), VIOLET), tools='basket', clip='polish', at=(128.4, 74.0), face=-60, lines=(
        "I water them at night with cold tea. They like it when it is a little sad.",
        "The mushrooms glow brighter when somebody tells the truth. So go on.",
        "Lumi was born in that tree over there. She visits on Sundays and says it has got smaller.",
        "Do not pick the lamps. They come down when they are ripe, and then you may keep one.")),
    dict(name='Swanson', job='who rents out the swans', fig=('maker', 'cat'), dye=(NAVY, IVORY), tools='rod', clip='hold', at=(133.6, 66.0), face=90, lines=(
        "A swan for an hour? They are glass, they are gentle, and they know the way.",
        "The third one is always late. He looks at himself in the water. Who can blame him?",
        "Mezzo writes her songs on number two. It is why he hums.",
        "Rule one: no racing. Rule two: if you race, tell me who won.")),
    dict(name='Dredge', job='who looks after the boiler', fig=('maker', 'mole'), dye=((.44, .28, .20), SLATE), tools='hammer', clip='hammer', at=(146.0, 166.0), face=60, lines=(
        "Up there they have the lights. Down here we have the warm.",
        "She is called Big Bertha and she likes to be spoken to from the left.",
        "When Overtone plays the deep one, all my pipes sing along. I knock. I am clapping, really.",
        "There is a noodle coming out of pipe nine. Been there for years. I am afraid to pull.")),
    dict(name='Old Copper', job='the first robot of the city', fig=('robot', 'round'), dye=((.50, .30, .18), (.30, .44, .40)), tools='cup', clip='idle', at=(160.0, 184.0), face=-40, lines=(
        "I was number one. They counted from me. It is a great responsibility.",
        "When I was built there was only the Cube, a lamp, and a very surprised man.",
        "I moved down here because of my knees. They like the warm. So does the rest of me.",
        "Bit is number ten thousand and one. He calls me Grandpa. I have saved it in three places.")),
    dict(name='Zenith', job='who walks on the glass way', fig=('traveller', 'ram'), dye=(IVORY, VIOLET), tools='', clip='wave', at=(-20.0, 254.8), face=180, lines=(
        "Come up on the glass way! Do not look down. All right, look down. Lovely, is it not?",
        "I have lived on the top floor for so long that I say good morning to the clouds.",
        "Contour measured the towers. The tallest one is the one you stand in front of.",
        "The rain gets here first. We let it through when we are done with it.")),
    dict(name='Mira and Mirror', job='who has a very good reflection', fig=('cloak', 'hat'), dye=(TEAL, ROSE), tools='book', clip='read', at=(62.0, 254.6), face=170, lines=(
        "We are one person. The other one is in the window. She is the punctual one.",
        "My reflection waved first today. I have decided not to think about it.",
        "Vela wrote our street down twice, once for each of us.",
        "In the evening the whole sky lies down on the Heights to sleep. Watch the glass.")),
    dict(name='Pip and Pop', job='who are saving up for a star', fig=('robot', 'round'), size=.72, dye=(ROSE, TEAL), tools='', clip='wave', at=(-20.0, 312.0), face=-30, lines=(
        "We have four coins and a button. How much is a small star?",
        "I am Pip. I am also Pop. We take turns. It is Pop's turn to be tall.",
        "Comet Kit says you cannot buy them. He says you can only be early.",
        "If you see one fall, shout, and we will bring the basket.")),
    dict(name='Captain Lumen', job='driver of the light tram, on her break', fig=('squire', 'sotter'), dye=(NAVY, AMBER), tools='cup', clip='idle', at=(112.0, 200.0), face=-90, lines=(
        "The tram drives itself. I am there so that it does not feel alone.",
        "All aboard for the Heights, the Gearworks, the Arcades, and wherever you fall asleep!",
        "It runs on yesterday's daylight. On a grey day we are a bit slow and very thoughtful.",
        "Tock ran after us again. We were still standing. He overtook us.")),
)

THREADS = (
    dict(key='p_noodle', name='The other end of the noodle', steps=(
        ('Chef Udo', "One noodle, and I have never seen its other end! Slurp has an idea. He never says it in front of the soup. Ask him."),
        ('Slurp', "Between us: I once smelled broth in the Undercity. From a pipe. Dredge would know. He knows all his pipes by their first names."),
        ('Dredge', "Pipe nine! So THAT is what it is. I tied a bow in it, so that nobody trips. Tell the frog his noodle is in good hands."),
        ('Chef Udo', "A bow? He tied a BOW in it? That is the kindest thing anybody has ever done to my noodle. Free soup for the Undercity. For ever."))),
    dict(key='p_record', name='One record left', steps=(
        ('Pixel', "I cannot beat HILDA. Nobody can. How does she do it? You ask her. She thinks I am asking for a friend."),
        ('Hilda High', "The secret? I stop. Everybody plays until they lose. I stopped once, while it was still lovely. Ask Snooze, he was there."),
        ('Snooze', "Zzz... I was the machine... zzz... before I had legs. She said 'thank you' and went home. Nobody ever says thank you. So I kept her name up."),
        ('Pixel', "You WERE the machine? And all you wanted was... Oh. Thank you, Snooze. For all of it. ... Did the board just blink? It says PIXEL. It says PIXEL!"))),
    dict(key='p_kite', name='The kite of stars', steps=(
        ('Orrery Vane', "Three stars and a tail, like a kite. I saw it when I was nine and never again. Contour has old maps. Of the sky, too, I think."),
        ('Contour', "Hm. Hm! Here. 'Kite, seen over the Gearworks, moving.' Moving? Stars do not go for a walk. Ask Foreman Brace about that year."),
        ('Foreman Brace', "That year? We tested the first flying lamps. Four of them, on a string. For a birthday. Some child on the hill had turned nine."),
        ('Orrery Vane', "For a birthday. On the hill. Nine. ... They flew it for ME? ... Excuse me. There is something in the great eye. And in both of mine."))),
    dict(key='p_grandpa', name='Number one and number ten thousand and one', steps=(
        ('Old Copper', "I have a present for little Bit, but my knees do not do stairs. It is a bolt. My first one. Would you ask the Doctor if it fits him?"),
        ('Doctor Solder', "Number one's first bolt! It is far too big for Bit. But wait. Mainspring can make it into something small that ticks."),
        ('Mainspring', "Done. A small bell, from a big bolt. When Bit runs, it will ring in the Undercity too. It is the same iron. It remembers."),
        ('Old Copper', "Listen. ... There! That is him, on the plaza, running. And now he stands still. And now he is running again. Oh, that boy."))),
    dict(key='p_swan', name='Why the third swan is late', steps=(
        ('Swanson', "The third swan is late, every evening, by the same four minutes. I have oiled him, scolded him and sung to him. Ask Fern, she is out here at night."),
        ('Fern Lightly', "He stops at the lilies. There is a light in the water there and he waits until it goes out. I think it is somebody's lamp from above."),
        ('Mira and Mirror', "At nine? That is my window. I read for four minutes and then I turn the lamp off. The other one of me says there is always a swan."),
        ('Swanson', "He says good night to a WINDOW? ... Four minutes. Right. New timetable. All the swans wait for the third one."))),
    dict(key='p_word', name='A rhyme for prism', steps=(
        ('Mezzo', "My song is finished except for one word. Nothing rhymes with 'prism'. Therefore, at the riddle house, always knows how things end."),
        ('Therefore', "'Prism.' Hm. It ends in a hum. Therefore, the rhyme is not a word. My wife would ask: who hums best in this city?"),
        ('Auntie Ohm', "Who hums best? My batteries, dear! When they are happy. Here, take this one. It has been told a very good story."),
        ('Mezzo', "It hums! It hums exactly where the word should be! Overtone! Switch everything off! We play it with ONE battery!"))),
)

# what the eight from the plaza have to say since the city has grown
MORE = {
    'Unit Seven': ("Auntie Ohm sells me two batteries. One is for a friend. Probability that it is you: rising.", "I have visited all seven districts. My favourite is the one I am in. This has always been true.", "Warning: the noodles are hot. Second warning: you will not care."),
    'Professor Quill': ("My sister keeps the riddle house. Or does she? You see how our dinners were.", "What goes round the city all day and never gets dizzy? The light tram. Or Tock.", "The Undercity is a riddle whose answer is 'warm'."),
    'Lumi': ("I was born in the Night Gardens, on the third branch. Fern still keeps my jar.", "Light goes up the hill in the evening and slides down in the morning. I have seen it with my boots off.", "At the Lightworks they ask a beam politely. That is all the magic there is."),
    'Gearwin': ("The Clock Core gives the beat, the Cube does the dance. I do the oiling.", "Old Copper taught me which bolts are ticklish.", "If a wheel in the Gearworks waves at you, wave back. It is a new one."),
    'Vela': ("Contour draws faster than I walk now. So I have started to run.", "Seven districts, two hundred towers, and one bench that is not on the map. I am keeping it.", "Go up the glass way when the rain stops. The whole map lies there and shines."),
    'Bit': ("Beep! Grandpa Copper lives down the stairs! Forty-eight stairs! Beep!", "I am number ten thousand and one! That is ten thousand friends and me! Beep!", "Pip and Pop and me have a club! The password is beep!"),
    'Archivist Mox': ("Miss Pane lends the books out. OUT. Into the hands of people. I am quite calm about it.", "We are missing one book. It is glass, so it may be right in front of us.", "The observatory writes to us every morning: 'Still there.' I file it under good news."),
    'Echo': ("There is a very good wall in the Undercity. ...in the Undercity.", "Under the dome I say it once and hear it nine times. Nine times. Nine times.", "Somebody answered me from the hill last night. It was not me. It was not me?"),
}

_r = lambda which: ('robot', which)
# little scenes: u, v, face, who, what is in the hands, what they do
SCENES = (
    (-142.6, 40.2, 180, _r('round'), '', 'talk'), (-142.0, 38.0, 0, ('critter', 'fox'), 'cup', 'talk'), (-149.6, 78.4, 90, ('traveller', 'owl'), 'book', 'read'), (-142.8, 84.0, -90, ('maker', 'cat'), 'lute', 'play'), (-144.8, 86.0, -40, _r('square'), '', 'idle'), (-163.4, 57.6, 0, ('cloak', 'patches'), 'bowl', 'polish'), (-165.6, 57.4, 20, _r('bell'), '', 'wave'),
    (-132.0, 63.2, 0, ('critter', 'bear'), 'bowl', 'polish'), (-172.6, 62.4, 60, ('maker', 'hog'), 'broom', 'sweep'), (-149.8, 104.0, 90, ('critter', 'mouse'), '', 'wave'),          # under the glass of the arcades
    (-153.0, 164.4, -30, _r('square'), 'hammer', 'hammer'), (-137.0, 156.0, 160, _r('round'), 'hammer', 'hammer'), (-138.6, 184.0, -120, ('maker', 'hog'), 'hammer', 'hammer'), (-155.6, 180.0, 40, _r('bell'), 'basket', 'idle'), (-148.0, 170.0, 90, _r('lamp'), '', 'talk'), (-145.8, 170.2, -90, ('traveller', 'badger'), 'book', 'talk'), (-136.0, 134.4, 0, _r('square'), 'broom', 'sweep'),          # work in the yard
    (127.0, 44.6, 20, ('critter', 'rabbit'), 'basket', 'polish'), (156.0, 40.6, 180, ('cloak', 'shawl'), 'book', 'read'), (160.0, 90.6, -20, ('traveller', 'owl'), 'lute', 'play'), (158.0, 93.6, 170, _r('round'), '', 'wave'), (134.0, 88.0, 90, ('cloak', 'hat'), 'rod', 'hold'), (171.0, 52.0, 90, ('critter', 'fox'), '', 'talk'), (173.2, 52.2, -90, ('maker', 'cat'), '', 'talk'),          # evening in the gardens
    (147.6, 180.6, 140, ('maker', 'mole'), 'hammer', 'hammer'), (158.4, 164.0, -60, ('maker', 'frog'), 'bowl', 'polish'), (142.0, 190.0, 40, _r('round'), '', 'talk'), (143.8, 188.2, -140, ('traveller', 'ram'), 'cup', 'talk'), (164.0, 150.0, 180, _r('lamp'), 'book', 'read'), (140.4, 152.0, 60, ('cloak', 'keeper'), 'broom', 'sweep'),          # warm under the street
    (-60.0, 254.4, 0, _r('lamp'), 'broom', 'sweep'), (20.0, 249.6, 180, ('cloak', 'shawl'), '', 'talk'), (21.8, 247.9, 150, ('traveller', 'otter'), '', 'talk'), (90.0, 255.0, 0, ('critter', 'bear'), 'basket', 'idle'), (-90.0, 249.4, 180, _r('square'), 'book', 'read'), (150.0, 254.6, 10, ('maker', 'goose'), 'basket', 'idle'),          # among the towers
    (22.0, 316.0, 30, ('traveller', 'owl'), 'book', 'read'), (-14.4, 330.0, 90, ('cloak', 'keeper'), '', 'idle'), (15.0, 331.0, -80, ('critter', 'mouse'), '', 'wave'), (-60.0, 316.0, 0, ('cloak', 'hat'), 'cup', 'polish'), (62.0, 314.0, 20, _r('round'), '', 'idle'), (-150.0, 300.0, 90, ('maker', 'tortoise'), 'basket', 'idle'),          # on the hill
)

WALKS = (
    dict(p=((0, 124), (0, 212)), side=4.4, n=9), dict(p=((-36, 124), (-36, 210)), side=2.6, n=4), dict(p=((36, 124), (36, 210)), side=2.6, n=4), dict(p=((-100, 108), (-28, 108)), side=2.6, n=4), dict(p=((28, 108), (100, 108)), side=2.6, n=4),
    dict(p=((-108, 12), (-108, 208)), side=2.9, n=5), dict(p=((108, 12), (108, 208)), side=2.9, n=5), dict(p=((-170, 217), (170, 217)), side=2.9, n=12), dict(p=((-170, 252), (170, 252)), side=2.6, n=16), dict(p=((-170, 274), (-6, 274)), side=2.2, n=6), dict(p=((6, 274), (170, 274)), side=2.2, n=6),
    dict(p=((-146, 14), (-146, 50)), side=1.7, n=7), dict(p=((-146, 72), (-146, 112), (-146, 134)), side=2.0, n=6), dict(p=((-112, 60), (-138, 60)), side=2.4, n=6), dict(p=((-154, 60), (-172, 60)), side=2.0, n=3), dict(p=((-112, 166), (-132, 166)), side=1.2, n=3),
    dict(p=((112, 60), (126, 60), (130, 70), (130, 94), (146, 98), (164, 97)), side=1.0, n=7), dict(p=((165, 94), (166, 78), (171, 60), (169, 39), (160, 30), (140, 28), (126, 34), (124, 46), (126, 58)), side=1.0, n=8), dict(p=((130, 50), (142, 45), (152, 46)), side=.8, n=2),
    dict(p=((142.5, 146), (142.5, 160)), side=.6, n=2), dict(p=((164, 146), (165, 160), (165, 182)), side=.8, n=4), dict(p=((137.6, 182), (141, 193.5), (149, 193.5)), side=.3, n=4), dict(p=((36, 222), (36, 270)), side=2.6, n=3), dict(p=((-36, 222), (-36, 270)), side=2.6, n=3), dict(p=((-108, 222), (-108, 270)), side=2.6, n=3), dict(p=((108, 222), (108, 270)), side=2.6, n=3),
    dict(p=((-112, 299), (-10, 299)), side=.9, n=3), dict(p=((10, 299), (112, 299)), side=.9, n=3), dict(p=((-150, 280), (-150, 348)), side=1.2, n=3), dict(p=((150, 280), (150, 348)), side=1.2, n=3),
)
CHILDREN = ((-146, 60, 3.2, 5), (-150, 118, 1.6, 3), (146, 92, 1.8, 4), (160, 172, 1.8, 3), (0, 313, 3.0, 5), (-126, 252, 1.4, 3))          # a middle, a radius, how many run round it

CAST = dict(walk=(_r('round'), ('critter', None), _r('square'), ('traveller', None), _r('lamp'), ('maker', None), ('cloak', 'patches'), _r('bell'), ('cloak', 'shawl')), tools=('basket', None, None, 'book', None, 'cup', None), door='basket',
            kids=(_r('round'), ('critter', 'mouse'), _r('bell'), ('critter', 'rabbit'), ('maker', 'squirrel')))
MOTH = ((.62, .70, .92), (.44, .84, .90)); GLASS = ((.50, .62, .72), (.70, .78, .86))
BEASTS = (('pigeon', -146, 116, 2.4, 5, MOTH), ('pigeon', 134, 78, 2.0, 5, MOTH), ('pigeon', 168, 32, 2.6, 5, MOTH), ('pigeon', 0, 250, 3.0, 6, GLASS), ('pigeon', 30, 331, 2.6, 5, MOTH), ('cat', 152, 158, 2.4, 2, GLASS), ('cat', -120, 57, 1.6, 2, GLASS), ('cat', 40, 252, 2.4, 2, GLASS), ('rabbit', 120, 96, 3.0, 3, MOTH), ('rabbit', -70, 330, 3.0, 3, MOTH))

# who may sit across from you on the light tram
MATES = (
    dict(name='Odette Fray', job='who collects endings', fig=('traveller', 'otter'), dye=(TEAL, IVORY), size=0.98, hello="Oh, good, somebody to talk to! I ride the ring twice before supper.", bye='This is me. Tell me one day how it ended!',
         moods=dict(calm='Soft ones. My favourite kind of evening.', scary='Oh! Then hold on to the pole.', fast='You are in a hurry? On a tram? I like you.', clever='Aha. I can see you count the lamps, too.'),
         opens=('Then listen.', 'Or this one. I finished it on this very bench.', 'And there is one I give to everybody.'), yes='You will thank me. Or you will be up all night. Both are fine.', no='No? That is all right. There is a game for every seat on this tram.',
         stories=("I write down how games end. Only the last sentence. I have four hundred notebooks and not one beginning.", "I once cried at a puzzle. It was a very good puzzle.", "The mouse behind me has been riding since Tuesday. Nobody has asked. I think somebody should.")),
    dict(name='Watt Else', job='a robot on his day off', fig=('robot', 'round'), dye=(AMBER, STEEL), size=0.95, hello='Hello! I am off duty. It is my first time. I do not know what to do with my hands.', bye='My stop! I am going to look at a pond. Wish me luck.',
         moods=dict(calm='Calm. I will lower my fans.', scary='I am not afraid of anything. Please do not turn off the light.', fast='Fast! My knees are rated for it.', clever='Good. I have a spare brain in my bag.'),
         opens=('I have calculated this one for you.', 'Second result. My pointer moved all by itself.', 'And this one I simply love. That is not a calculation.'), yes='Hooray! I have been useful on my day off. Do not tell the Foreman.', no='Understood. I am not hurt. I have no part for that. I looked.',
         stories=("I was built to say 'mind the gap'. There is no gap. I have asked for one.", "On Mondays I polish the rails. On this day I sit on top of the rails. It feels very different.", "Doctor Solder says I have a new noise. I think it is happiness. She is going to oil it anyway.")),
    dict(name='Percival Ambit', job='a mapmaker, mostly retired', fig=('maker', 'tortoise'), size=0.95, hello='Sit, sit. At my speed, a tram is a wild thing.', bye='Ah, my stop. By the time I have stood up it will be the next one.',
         moods=dict(calm='Very wise. Nothing good was ever hurried.', scary='Hm! I drew a map of a haunted house once. It moved.', fast='Goodness. I shall watch.', clever='Then we are two. Let me think. Slowly.'),
         opens=('Let me see. Yes.', 'There is another, if you turn the corner.', 'And off the edge of the map lies this one.'), yes='Splendid. Mark it well. Good things are easy to lose.', no='No matter. One learns the way by walking the wrong one.',
         stories=("I mapped this city four times. It moved four times. We respect each other now.", "My first map had a hole in it. A small town lives there now, quite happily.", "People ask for the shortest way. In sixty years nobody asked me for the best one.")),
    dict(name='Nim Quickstep', job='who is late for everything', fig=('critter', 'fox'), size=0.92, hello='Is this seat free? I am late, but I have been late since spring, so there is no rush.', bye='Got to run! I am late for being early!',
         moods=dict(calm='Calm? Is that the thing with sitting?', scary='Ooh. Under the blanket, one eye open?', fast='YES. Finally, somebody who understands.', clever='I like those. I press everything until it opens.'),
         opens=('Quick, before my stop!', 'Also! Also this!', 'Last one, best one. I say that every time.'), yes='Ha! Knew it. I am never wrong, I am only late.', no='Next! There is always a next.',
         stories=("I raced this tram on foot once. I won. Then I remembered I had wanted to get on.", "I have beaten every rooftop in town except the one with the goose.", "My record for finding a new favourite game is eleven seconds. It was the cover. It had a hat.")),
)
RIDE = dict(model='pri_tram', p=((108, 14), (108, 211), (102, 217), (-102, 217), (-108, 211), (-108, 14)), stops=(('The Night Gardens', 0.08), ('The Undercity', 0.26), ('The Glass Heights', 0.50), ('The Gearworks', 0.72), ('The Neon Arcades', 0.93)),
            on='Step onto the light tram', off='Step off', hello='It hums. It is glad you came. Press E to step off.', bye='The tram blinks twice. That means goodbye.', fast=5.6, wait=9.0, seat=(-1.78, 0.0, 0.32), mate=(-0.18, 0.0, 0.79, -90), mates=MATES, half=(3.9, 1.35), lift=0.03, steam=False,
            bell='glasstram', rail='pri_rail', lamps=((-1.6, 0, 2.6), (1.6, 0, 2.6)), glow=(1.0, 0.82, 0.56), crew=((_r('bell'), 2.75, 0.0, 0.72, 90, '', 'idle', 910), (('critter', 'mouse'), 1.82, 0.45, 0.79, 90, '', 'sit', 911)))
BOATS = ()
MOORED = (('pri_swan', 141, 58, 30, -0.72), ('pri_swan', 141.4, 74, 110, -0.72), ('pri_swan', 163, 59, 200, -0.72), *(('pri_lily', u, v, 40 * u, -0.70) for u, v in ((138, 54.6), (145.6, 62), (144, 80), (137.8, 86), (143.8, 89.6), (138.6, 68), (158, 55), (166, 62), (160.6, 62.4), (147, 55))))
PARADE = dict(p=((0, 128), (0, 211), (0, 217), (0, 250), (0, 268), (0, 283)), tune='robotmarch', sparks=((.45, .9, 1.0), (.8, .6, 1.0), (1.0, .8, .45)),
              band=tuple((fig, ('horn', None, 'lute', None, 'crystal', None)[i % 6], 0.8 if i % 5 == 3 else 1.0) for i, fig in enumerate((_r('bell'), _r('lamp'), _r('round'), _r('round'), _r('square'), _r('square'), _r('lamp'), _r('bell'), _r('round'), _r('lamp'), _r('square'), _r('round')))))
EVENTS = (
    dict(key='bell', words='The Clock Core strikes. Every robot in the city taps along.', long=26, rings=3), dict(key='parade', words='Boots on the avenue! The robots are practising their march again.', long=95),
    dict(key='shower', words='A fine rain over Prism City. All the lights lie down in the street.', long=55), dict(key='stars', words='Look up! Stars are falling over the Observatory. Make a wish, make two.', long=50, sound='chime4'),
)
EVERY = (95.0, 170.0)
WORDS = dict(splash='Splash! A glass swan looks at you, then politely looks away.')
CALLS = {
    'arcade': ('Next one is on me!', 'Insert coin. Or a smile.', 'Fresh noodle! The noodle!', 'Mind the light, it is wet.'), 'gears': ('Oil on the left!', 'Good morning, number ten thousand!', 'Tight? Tight!', 'Watch your scarf!'),
    'glow': ('Shh, it is opening.', 'Did you see that one blink?', 'Lovely dark tonight.', 'Smell the blue ones.'), 'under': ('Warm down here, eh?', 'Mind the pipe!', 'She is humming tonight.', 'Room by the boiler!'),
    'heights': ('Look up. No, higher.', 'Which one is my window?', 'After you, please.', 'I took the stairs. All of them.'), 'stars': ('There! No. There!', 'Breathe quietly.', 'That one is Bernard.', 'You can see my house!'), 'square': ('It turned! Did you see?', 'Good evening, unit!', 'Beep. I mean, hello.'),
}
