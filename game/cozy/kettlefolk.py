"""The people of Kettleton (stage C2 of the living cities): who they are, where they stand and every line they say. Data only; townsfolk.py brings them to life.

PEOPLE   name, job, figure (kind, which), tools, what they do until you come, then either a place and a spot inside it (x, y, way they face) or a spot in the street
         (at: u, v; face: 0 looks to -v, 90 to +u, 180 to +v, -90 to -u), and their lines. A line is not said twice while there are others left.
THREADS  small stories told by several people: you hear the next piece when you talk to the person whose turn it is.
MORE     further lines for the eight who have lived here from the beginning.
SCENES   people without a name who are busy with something in the street.
WALKS    where the others go for a walk (who goes in and out of the real doors follows from the doors themselves).
EVENTS   what happens every few minutes."""

PEOPLE = (
    # ------------------------------------------------ behind the doors
    dict(name='Poppy Crumb', job='master baker', fig=('maker', 'pig'), tools='spoon bowl', clip='stir', **{'in': 'bakery'}, spot=(1.7, 9.4, 25), lines=(
        "The oven was lit the day I was born and it has never gone out. We are both a little warm-hearted because of it.",
        "Rusk folds, I bake, and between us we have never burnt a loaf. Not one that anybody can prove.",
        "Take the stairs at the back if you like. They come out on the quay, where the flour boats used to land.",
        "Damson over in the garden buys my old bread for the birds. Then she sends me plum jam. I call that a good trade.",
        "You can tell a loaf is done by knocking on it. If somebody answers, it is not done.")),
    dict(name='Rusk', job="the baker's apprentice", fig=('critter', 'mouse'), size=.8, tools='basket', clip='polish', **{'in': 'bakery'}, spot=(0.85, 3.9, -12), lines=(
        "I get up at four. The bread gets up at five. I am still winning.",
        "Poppy lets me shape the rolls. The ones that look like hats are mine.",
        "Digby takes six rolls for the first tram every morning. He says they are for the passengers. There are no passengers at six.",
        "One day I will bake a loaf as big as the tram. I have already measured the tram.")),
    dict(name='Quillon', job='the bookseller', fig=('maker', 'tortoise'), tools='book', clip='read', **{'in': 'books'}, spot=(-2.8, 5.6, 30), lines=(
        "No hurry. The good books wait. The very good ones hide.",
        "I have read everything on the left wall. I started when it was a smaller wall.",
        "Up the steps in the corner there is a terrace on the roof. Take a cushion, bring it back.",
        "Juno paints the river from my roof when it rains. I tell her rain is wet. She tells me that is the point.",
        "Somebody returns the same book every spring, and every spring there is a new pressed flower in it.")),
    dict(name='Myrtle', job='who is writing a very long story', fig=('traveller', 'owl'), tools='brush book', clip='stir', **{'in': 'books'}, spot=(3.2, 6.6, -60), lines=(
        "Chapter forty. The hero has finally found the front door.",
        "I put everybody in town into my story. Cinder is a dragon. Cinder does not know yet.",
        "Quillon says a book is finished when you stop writing. That sounds too easy.",
        "I need a word for the smell of rain on warm stone. If you find it, leave it on the table.")),
    dict(name='Fern', job='keeper of the glass garden', fig=('maker', 'goose'), tools='basket', clip='polish', **{'in': 'flowers'}, spot=(-2.1, 9.0, 50), lines=(
        "Walk slowly in here. The ferns uncurl if they think nobody is watching.",
        "The big one at the back opens only for people who water it. It is a little proud.",
        "Pip sells my flowers in the square. The crooked ones go first. People like a flower with a story.",
        "Old Sprig says he planted the palm. The palm says nothing, so we let him.",
        "Warm glass, wet leaves, a bit of humming. That is all the magic there is.")),
    dict(name='Old Sprig', job='who planted the palm', fig=('traveller', 'ram'), tools='cup', clip='polish', **{'in': 'flowers'}, spot=(2.5, 17.5, -70), lines=(
        "I was as tall as this palm once. Well. It was as small as me.",
        "Ambrose's bees come in through the third window from the left. We leave it open for them.",
        "Fern sings to the seedlings. I only talk to them. Mine grow slower but they are better informed.",
        "Sit a minute. Nothing in a garden was ever late.")),
    dict(name='Woolsey', job='who knits for the whole town', fig=('traveller', 'ram'), tools='knitting', clip='polish', **{'in': 'knit'}, spot=(-2.6, 6.8, 40), dye=((.62, .42, .32), (.38, .26, .30)), lines=(
        "Yes, it is my own wool. No, it does not tickle.",
        "That ball in the middle? It began as a sock. I got carried away.",
        "Hazel learned to knit on that stool. Now she is faster than me. I tell everybody I let her win.",
        "Bobbin mixes the colours. Yesterday he made a blue so blue that the cat apologised to it.",
        "A dropped stitch is just a very small window.")),
    dict(name='Bobbin', job='who mixes the colours', fig=('maker', 'squirrel'), tools='brush bowl', clip='stir', **{'in': 'knit'}, spot=(3.1, 5.2, -50), lines=(
        "Onion skins for gold, walnut for brown, and for red I do not tell.",
        "My tail was green for a week. Best week of my life.",
        "Damson gives me the skins of her plums. Half of Kettleton is wearing jam and has no idea.",
        "Give the big ball a push. Go on. Everybody wants to.")),
    dict(name='Tock', job='the toy maker', fig=('maker', 'squirrel'), tools='hammer', clip='hammer', dye=((.55, .40, .24), (.27, .34, .42)), **{'in': 'toys'}, spot=(2.6, 6.4, -30), lines=(
        "The little train has gone round this shop for eleven years. It has never once asked where it is going.",
        "Every toy gets one secret. The rocking horse has a pocket. The duck knows a song.",
        "The back door leads to the yard. If a hoop rolls past you, please roll it back.",
        "Button tests everything. If Button cannot break it in a day, it is ready.",
        "I once made a tin moon for The Little Moon. Flicker hung it up the wrong way round, and it was better.")),
    dict(name='Button', job='chief toy tester', fig=('critter', 'fox'), size=.72, tools='', clip='wave', **{'in': 'toys'}, spot=(-2.6, 3.4, 30), lines=(
        "I break toys. It is my actual job. Ask Tock.",
        "The train is called Gerald. Do not call it anything else.",
        "Twig and me are building a kite so big that it takes two to carry it and four to be scared of it.",
        "When I grow up I want to be medium.")),
    dict(name='Marjoram', job='the postmistress', fig=('maker', 'goose'), dye=((.28, .33, .45), (.62, .52, .38)), tools='', clip='polish', **{'in': 'post'}, spot=(1.8, 7.4, 0), lines=(
        "Every letter goes out the same day. Even the ones without an address. Those take a little longer to arrive.",
        "Barnaby carries the letters for the square, Dash carries the ones that cannot wait.",
        "Three pigeonholes, three parts of town. If you have quick hands, I have a full sack.",
        "Somebody writes to the river every month. Wade reads it out loud from his boat. It seems right.",
        "A parcel that rattles is a present. A parcel that ticks is from Tock.")),
    dict(name='Dash', job='the express messenger', fig=('critter', 'rabbit'), tools='', clip='idle', dye=((.52, .28, .22), (.30, .38, .36)), **{'in': 'post'}, spot=(-3.0, 3.6, 50), lines=(
        "Can't stop. Well, I can stop. I just don't tell anybody.",
        "From here to the top of the Steps in four minutes. Three if Cinder has not washed them.",
        "I once raced the tram. Digby waited for me at every stop. That was worse than losing.",
        "Marjoram never runs and she is never late. I do not know how she does it.")),
    dict(name='Velvet', job='who runs Nine Cushions', fig=('maker', 'cat'), tools='cup', clip='polish', **{'in': 'cats'}, spot=(-2.6, 7.2, 30), lines=(
        "Nine cushions, seven cats. The other two are for guests who behave.",
        "You do not choose a cat here. Sit down and see who has chosen you.",
        "Fig comes by every evening and greets them all by name. They pretend not to care. They wait by the door from six.",
        "Reed plays next door until late. The cats like the slow songs. I like it when he forgets the words.",
        "Shoes may stay on. Hurry may not.")),
    dict(name='Moss', job='a guest since Tuesday', fig=('traveller', 'badger'), tools='cup', clip='sit', **{'in': 'cats'}, spot=(3.0, 5.4, -40), lines=(
        "I came in for one cup of tea. That was Tuesday. There is a cat on my coat.",
        "I cannot get up. It would be rude.",
        "Velvet brings me soup. Beck brings me fish. The fish does not reach me.",
        "If anybody asks at the ferry, tell Wade I am coming. Probably.")),
    dict(name='Reed', job='who mends and plays anything with strings', fig=('maker', 'frog'), tools='lute', clip='play', **{'in': 'music'}, spot=(-2.4, 6.2, 30), lines=(
        "An instrument that is not played goes quiet inside. So I play all of them. In turns.",
        "The five bells will answer you if you listen first. Try to repeat what they say.",
        "Tumble bought his lute here. He paid with a song. I still have it.",
        "When the river is high, the drum hums on its own. I tell people it is me.",
        "Wrong notes are only notes that came too early.")),
    dict(name='Sonata', job='the singer', fig=('maker', 'cat'), dye=((.47, .33, .40), (.58, .52, .42)), tools='', clip='talk', **{'in': 'music'}, spot=(2.9, 7.6, -40), lines=(
        "La. No. Laaa. Yes. That was today's work.",
        "I sing on the bridge at dusk. The echo has a better voice, but I have better hats.",
        "Reed wrote me a song about soup. It is the saddest song I know.",
        "Lulu says I should sing in the pictures. The pictures are silent. I told her that is their loss.")),
    dict(name='Bramley', job='the potter', fig=('maker', 'hog'), tools='bowl', clip='stir', **{'in': 'pottery'}, spot=(3.0, 6.6, -40), lines=(
        "Clay remembers every finger that touched it. So wash your hands, but not too well.",
        "The wheel is free if you want a try. Slow at the bottom, brave at the top.",
        "Half the teapots in Kettle Tea House are mine. The ones with crooked spouts are Dab's. They pour better.",
        "My quills are very good for making holes in things. Mostly on purpose.",
        "The kiln has a temper. We feed it at noon and do not mention the weather.")),
    dict(name='Dab', job="the potter's apprentice", fig=('traveller', 'otter'), size=.88, tools='brush cup', clip='stir', **{'in': 'pottery'}, spot=(-3.2, 4.6, 40), lines=(
        "I paint the rims. If you see a thumbprint, that is my signature.",
        "Bramley says I am ready to make a big one. I have been thinking about it for a month.",
        "I made a bowl for every cat at Nine Cushions. They sleep in them. They are not that kind of bowl.",
        "Glaze is grey until the fire gets it. Then it turns out to have been blue all along.")),
    dict(name='Damson', job='the jam cook', fig=('maker', 'pig'), dye=((.47, .30, .40), (.60, .47, .30)), tools='spoon', clip='stir', **{'in': 'jam'}, spot=(-1.7, 6.0, 40), lines=(
        "Stir to the left for plum, to the right for berry, and never, ever stop to look out of the window.",
        "It is ready when a drop sits still on a cold plate and thinks about its life.",
        "Ambrose gives me honey, I give him empty jars. Neither of us has ever counted.",
        "Tansy ate the labels once. That year everything was called Surprise.",
        "Poppy and I were at school together. She burnt the school kitchen. I made it smell nice.")),
    dict(name='Tansy', job='who picks the berries', fig=('critter', 'mouse'), size=.78, tools='basket', clip='polish', dye=((.35, .41, .28), (.63, .44, .22)), **{'in': 'jam'}, spot=(2.7, 3.6, -40), lines=(
        "One for the basket, one for me. One for the basket. One for... no, that was mine too.",
        "The best berries grow behind the beehives. The bees know. The bees let me.",
        "I am allowed to lick the spoon if I say which berry it was. I always say plum.",
        "Damson hums when it is nearly done. You can set a clock by it.")),
    dict(name='Mister Flicker', job='the projectionist', fig=('maker', 'mole'), tools='', clip='polish', dye=((.33, .30, .36), (.66, .42, .28)), **{'in': 'cinema'}, spot=(3.6, 12.9, 180), lines=(
        "I do not see very well. I listen to the pictures. This one sounds blue.",
        "The film goes round, the light goes straight, and in between there is a story. Do not ask me how.",
        "Digby is my cousin. He drives in circles, I roll in circles. It runs in the family.",
        "Tonight we show little pieces of every game in the galaxy. Tomorrow also. I like them.",
        "The tin moon over the door is by Tock. Everybody says it is upside down. It is the rest that is upside down.")),
    dict(name='Lulu', job='who shows you to your seat', fig=('maker', 'cat'), dye=((.55, .20, .20), (.72, .60, .34)), tools='', clip='idle', **{'in': 'cinema'}, spot=(-3.6, 3.2, 40), lines=(
        "Row two, the seat that squeaks. It is the best one, trust me.",
        "I have seen the end of every picture and the beginning of none. I am always at the door.",
        "Sonata hums along. In a silent film. Beautifully.",
        "Popcorn is on the house. Please do not feed the piano.")),
    # ------------------------------------------------ out in the streets
    dict(name='Digby', job='the tram driver', fig=('maker', 'mole'), tools='', clip='salute', at=(111.6, 58.6), face=-90, lines=(
        "Five stops, one line, no hurry. Hop on when she stands still.",
        "The tram stops for anybody. Ducks, hats, people who are thinking.",
        "Flicker is my cousin. We both like things that go round and hum.",
        "Rusk brings me rolls at six. They are for the passengers. I am very fond of the passengers.",
        "She has a bell, a whistle and a cough. If you hear all three, step back.")),
    dict(name='Captain Wade', job='the ferry captain', fig=('maker', 'frog'), dye=((.28, .33, .45), (.62, .33, .22)), tools='', clip='wave', at=(12.0, 260.6), face=180, lines=(
        "The river goes one way. I go both. That is why they call me captain.",
        "I read the river its post on Sundays. It never writes back, but it listens.",
        "Beck says there is a fish here as long as a punt. Beck also says he is a good cook.",
        "Moss has a ticket from Tuesday. I keep his seat dry.",
        "Falling in is free. Climbing out is a skill. The stairs are over there.")),
    dict(name='Posy', job='who sells buns from a basket', fig=('maker', 'goose'), dye=((.58, .52, .42), (.62, .42, .32)), tools='basket', clip='idle', at=(-129.5, 166.0), face=-60, lines=(
        "Still warm! Well, warm-ish! Well, buns!",
        "Poppy bakes them, I shout about them. It takes two.",
        "The pigeons know my timetable better than I do.",
        "Follow the lane round. It bends because the first baker walked it carrying a very wide tray.")),
    dict(name='Hob', job='the lamplighter', fig=('maker', 'hog'), dye=((.33, .30, .36), (.55, .40, .24)), tools='crook', clip='hold', at=(-31.0, 253.6), face=0, lines=(
        "Two hundred and eleven lamps. I say good evening to every one.",
        "The lamp by the third bridge goes out when somebody lies near it. It is a very useful lamp.",
        "Cinder and I start at opposite ends of town. We meet in the middle and share an apple.",
        "Dark is not the opposite of light. It is only where I have not been yet.",
        "Look up on the Steps at night. The windows make a second town in the sky.")),
    dict(name='Cinder', job='who sweeps the Steps', fig=('traveller', 'badger'), tools='broom', clip='sweep', dye=((.62, .42, .32), (.32, .38, .30)), at=(-12.5, 285.6), face=20, lines=(
        "Forty-five steps. Dust comes down, I go up. We nod to each other.",
        "Myrtle keeps looking at me and writing things down. Do I look like a dragon to you?",
        "The best view is from the very top, with your back to it, for a moment. Then turn round.",
        "Dash runs over my wet stairs every single day. One day I shall sell tickets.")),
    dict(name='Juno', job='who paints the river', fig=('traveller', 'owl'), tools='brush palette', clip='stir', dye=((.42, .25, .24), (.66, .56, .38)), at=(-50.0, 254.4), face=180, lines=(
        "I have painted this bridge ninety times. It keeps moving.",
        "Everybody thinks water is blue. Look again. It is mostly houses.",
        "Bobbin mixes my colours. He throws in a walnut for luck.",
        "Quillon has my first painting in his shop. It hangs behind the door. He says so that it is a surprise.")),
    dict(name='Beck', job='who is after one particular fish', fig=('traveller', 'otter'), tools='rod', clip='hold', at=(96.0, 262.2), face=180, lines=(
        "Shh. He is listening.",
        "He is as long as a punt and he has a moustache. We respect each other.",
        "I caught a boot once. It was Wade's. He was still in it.",
        "Moss promised to help me with the net. On Tuesday, he said.")),
    dict(name='Twig', job='who asks riddles', fig=('maker', 'squirrel'), size=.74, dye=((.35, .41, .28), (.62, .33, .22)), tools='', clip='wave', at=(127.4, 77.0), face=60, lines=(
        "What has a spout, a lid and a whole town around it? You are standing in it!",
        "What goes round all day and never gets dizzy? Bramley's wheel. Or Gerald the train. Both count.",
        "What gets wetter the more it dries? A towel! Velvet told me that one.",
        "What has forty-five teeth and never bites? The Steps! Get it?",
        "Button and me need a very long tail for a kite. If you see one that nobody is using, tell us.")),
    dict(name='Ambrose', job='the beekeeper', fig=('traveller', 'ram'), tools='crook', clip='hold', dye=((.60, .47, .30), (.58, .52, .42)), at=(-130.8, 30.0), face=30, lines=(
        "Stand still and hum. They think you are a very large flower.",
        "Lime blossom in June, bramble in July, and in August they just show off.",
        "Damson puts my honey into the plum jam. She thinks I cannot taste it.",
        "The bees know everybody in Kettleton. They like Fern best. I am third.",
        "If you get lost in the Garden Quarter, follow a bee. It also does not know, but it is confident.")),
)

THREADS = (
    dict(key='letter', name='The letter without a name', steps=(
        ('Marjoram', "Look at this one. No name, no street, only a drawing of a lamp. Would you ask Hob whether it is his?"),
        ('Hob', "A lamp, you say? That is the lamp by the third bridge, but I did not draw it. That is Juno's kind of line."),
        ('Juno', "I drew it years ago, for whoever keeps the river company at night. I never knew the name. Try the captain."),
        ('Captain Wade', "For me? In all these years nobody ever... Read it slowly. No, give it here, I will read it to the river. Thank you, friend."))),
    dict(key='kite', name='The kite with no tail', steps=(
        ('Twig', "The kite is finished! It only flies in circles because it has no tail. Woolsey has miles of wool. Would you ask?"),
        ('Woolsey', "A kite tail? Take the end of the big ball. It has been waiting for something important. But the colour should come from Bobbin."),
        ('Bobbin', "For a kite? Then it must be the red. The one I do not tell. There. Now it can be seen from the Steps."),
        ('Button', "It is SO long! Twig! TWIG! We need more kite!"))),
    dict(key='moustache', name='The fish with a moustache', steps=(
        ('Beck', "He took my best hook this morning. Politely. Ask Moss, he saw him once, before the cat."),
        ('Moss', "Saw him? I fed him. Rye crust, from the bakery. He would not touch anything else. Do not tell Beck I said fed."),
        ('Rusk', "A rye crust? For a FISH? With a moustache? Take the whole heel, please, and tell me what he says."),
        ('Beck', "Rye. All these years it was rye. He came up, he ate it, he looked at me. I put the rod down. We are friends now, I think."))),
    dict(key='song', name='The song that lost its end', steps=(
        ('Reed', "I have a tune with no ending. It stops like a stair in the dark. Sonata might have hummed the rest of it somewhere."),
        ('Sonata', "I only know the middle! I learned it from Velvet. She purrs it when she washes the cups."),
        ('Velvet', "That one? My grandmother sang it on the ferry. The end goes down, like the river, and then you are home."),
        ('Reed', "Down, and then home. Of course. Listen... there it is. I shall call it after you, if you do not mind."))),
    dict(key='moon', name='The upside-down moon', steps=(
        ('Mister Flicker', "People keep telling me the moon over my door hangs upside down. Ask Tock which way he meant it. I would like to know. I would not like to change it."),
        ('Tock', "Which way? Hm. I made it on a Tuesday, lying on my back. So it depends who is lying down. Bramley fired the glaze, he would remember."),
        ('Bramley', "There is a mark on the back. My thumb, at the bottom. If the thumb is at the top, it is upside down. If you ask me, it is a very nice thumb."),
        ('Lulu', "I looked. The thumb is on the side! So everybody was wrong, and the moon is only turning. I will tell him. He will be so pleased."))),
    dict(key='jam', name='One jar too many', steps=(
        ('Damson', "I counted the jars. There is one more than I made. It tastes of roses and I did not put roses in anything. Ask Fern, she knows roses."),
        ('Fern', "Those are my night roses! They open for one hour. Somebody was here in the dark. Old Sprig does not sleep much."),
        ('Old Sprig', "Caught. I made one jar, the way my wife did, and I was too shy to say so. So I put it with the others."),
        ('Damson', "His? Then it goes on the top shelf, with his name on it. And tomorrow he is teaching me. Thank you for asking around."))),
)

MORE = {
    'Mabel': ("Poppy Crumb and I share one rolling pin. She has it on weekdays.", "A bun a day keeps the grumbles away. Two buns, just in case.", "They say the town has grown. I say it has risen."),
    'Pip': ("Fern grows them, I give them names. That one is Geoffrey.", "I am small, but my basket is large. It evens out.", "If you walk to the glass garden, tell the big flower that Pip says hello."),
    'Grandpa Oak': ("I remember when the river was a puddle and the Steps were a step.", "Quillon saves me the books with large letters and small dragons.", "This bench is exactly warm enough between two and four."),
    'Clementine': ("My cups come from The Warm Wheel. If yours has a thumbprint, Dab says hello.", "Tea first. Then the rest of the day.", "The best table is the one where somebody has just started laughing."),
    'Barnaby': ("Marjoram sorts, I walk. I have the better view.", "My longest letter was nine pages. My heaviest was one word.", "Dash is faster than me, but I get offered more biscuits."),
    'Hazel': ("Woolsey taught me everything except how to stop.", "This is a scarf for the clock at the halt. It looks cold up there.", "Knit one, purl one, look at the clouds."),
    'Tumble': ("Reed says my lute is out of tune. I say the town is.", "I know forty songs. Thirty-nine are about soup.", "If you clap in time, I play faster. It is a law of nature."),
    'Fig': ("There are more cats at Nine Cushions on the River Walk. They told me to tell you.", "A cat that blinks slowly has just said something kind.", "I had a hat. A cat has it now. It suits her."),
}

# busy people without a name: u, v, face, (kind, which), tools, movement
SCENES = (
    (-139.6, 159.0, 180, ('maker', 'pig'), 'broom', 'sweep'), (-125.2, 181.2, -60, ('critter', 'fox'), 'basket', 'talk'), (-126.4, 180.2, 110, ('maker', 'tortoise'), 'cup', 'talk'),          # Bakers' Lane
    (-149.2, 168.6, 175, ('critter', 'bear'), 'basket', 'idle'), (-149.8, 166.9, 178, ('maker', 'goose'), 'basket', 'idle'), (-149.4, 165.2, 176, ('traveller', 'otter'), '', 'idle'),          # the queue at the bakery
    (133.6, 88.0, 60, ('maker', 'hog'), 'hammer', 'hammer'), (147.2, 74.6, -40, ('traveller', 'badger'), 'hammer', 'hammer'), (129.4, 29.0, 90, ('maker', 'squirrel'), 'brush bowl', 'stir'), (149.0, 43.0, -120, ('critter', 'bear'), 'broom', 'sweep'),          # the craft yards
    (138.0, 37.5, 0, ('critter', 'mouse'), '', 'wave'), (139.7, 36.0, 95, ('critter', 'rabbit'), '', 'wave'), (138.0, 34.6, 180, ('maker', 'frog'), '', 'wave'), (136.4, 36.0, -92, ('critter', 'fox'), '', 'wave'),          # children in a ring
    (128.8, 153.0, 90, ('maker', 'mole'), 'broom', 'sweep'), (131.6, 172.0, 20, ('traveller', 'owl'), 'book', 'read'), (133.2, 173.0, -60, ('critter', 'bear'), '', 'talk'), (121.0, 146.0, -90, ('maker', 'tortoise'), 'book', 'read'),          # waiting for the tram
    (-7.4, 253.2, 40, ('maker', 'frog'), 'lute', 'play'), (-5.4, 254.8, 20, ('critter', 'fox'), 'lute', 'play'), (-3.6, 252.6, -30, ('maker', 'cat'), '', 'talk'), (-6.4, 250.8, 160, ('critter', 'mouse'), '', 'wave'), (-3.8, 250.4, 190, ('maker', 'squirrel'), '', 'wave'),          # music on the River Walk
    (64.0, 254.8, 180, ('traveller', 'otter'), 'rod', 'hold'), (-88.0, 262.4, 180, ('critter', 'bear'), 'rod', 'hold'), (44.0, 254.8, 80, ('maker', 'pig'), 'basket', 'talk'), (45.6, 254.6, -90, ('critter', 'rabbit'), '', 'talk'),
    (22.0, 288.2, 0, ('traveller', 'owl'), 'book', 'read'), (-19.6, 302.6, 30, ('maker', 'tortoise'), 'book', 'read'), (-18.2, 303.0, -70, ('critter', 'mouse'), 'book', 'read'), (24.0, 328.6, 0, ('maker', 'cat'), 'cup', 'polish'), (5.2, 350.0, 0, ('critter', 'fox'), '', 'wave'), (-9.0, 349.0, 20, ('traveller', 'ram'), 'cup', 'talk'),          # the Steps
    (-128.6, 43.4, 90, ('maker', 'goose'), 'basket', 'polish'), (-144.0, 86.0, 20, ('traveller', 'ram'), 'broom', 'sweep'), (-134.0, 60.0, -90, ('critter', 'rabbit'), 'basket', 'polish'), (-117.0, 60.4, 70, ('maker', 'frog'), 'rod', 'hold'),          # the garden
)

# walks: points u, v; how far beside the line people keep; how many walk there
WALKS = (
    dict(p=((0, 124), (0, 212)), side=4.4, n=10), dict(p=((-36, 124), (-36, 210)), side=2.6, n=4), dict(p=((36, 124), (36, 210)), side=2.6, n=4), dict(p=((-100, 108), (-28, 108)), side=2.6, n=4), dict(p=((28, 108), (100, 108)), side=2.6, n=4),
    dict(p=((-108, 12), (-108, 208)), side=2.6, n=5), dict(p=((108, 12), (108, 208)), side=2.8, n=5), dict(p=((-172, 217), (-10, 217)), side=2.8, n=6), dict(p=((10, 217), (172, 217)), side=2.8, n=6),
    dict(p=((-172, 251.4), (-8, 251.4)), side=.7, n=6), dict(p=((8, 251.4), (172, 251.4)), side=.7, n=6), dict(p=((-112, 20), (-124, 22), (-136, 30), (-142, 44), (-141, 58), (-136, 72), (-127, 82), (-112, 88)), side=.9, n=5),
    dict(p=((-112, 126), (-124, 128), (-136, 133.5), (-145, 142), (-151, 153), (-153, 165), (-152, 177), (-147, 189), (-138, 199), (-127, 206), (-118, 210)), side=.4, n=8),
    dict(p=((112, 36), (127, 36), (139, 47), (141, 58), (146, 70), (146, 84), (131, 90), (112, 90)), side=.7, n=7), dict(p=((136, 140), (136, 210)), side=1.6, n=5), dict(p=((-172, 283.5), (172, 283.5)), side=1.6, n=8),
    dict(p=((0, 222), (0, 256), (0, 280), (0, 284), (0, 294), (0, 300), (0, 306), (0, 318), (0, 324), (0, 330), (0, 338), (0, 344), (0, 348)), side=1.7, n=8), dict(p=((-110, 303), (110, 303)), side=.4, n=5), dict(p=((-90, 326.6), (90, 326.6)), side=.3, n=4), dict(p=((-160, 259.6), (160, 259.6)), side=.5, n=4),
)
CHILDREN = ((-128, 173, 5.4, 5), (142, 38, 4.4, 4), (134, 166, 5.5, 4), (-14, 352, 4.5, 3))          # a middle, a radius, how many run round it

# what happens now and then: key, words, seconds it lasts
EVENTS = (
    dict(key='bell', words='The clock at the halt strikes. Market time!', long=26), dict(key='parade', words='Music! A little parade is coming down the avenue.', long=75),
    dict(key='shower', words='A warm shower passes over Kettleton.', long=48), dict(key='boat', words='A long whistle from the river. The flour boat is coming in.', long=70),
)
EVERY = (95.0, 170.0)          # seconds between one and the next

# the short things people call out as you pass, by district
CALLS = {
    'garden': ('Mind the bees!', 'Smell that? Lime blossom.', 'Lovely day for roots.', 'Hello, hello!'), 'bakers': ('Fresh rolls!', 'Is it still warm?', 'Hot tray, hot tray!', 'After you!'),
    'craft': ('Careful, wet paint!', 'Hold this. Thanks!', 'It fits! It fits!', 'Morning!'), 'halt': ('Is this the queue?', 'She is on time today.', 'Mind the rails!', 'All aboard!'),
    'river': ('Look, a fish!', 'What a tune!', 'Mind the edge.', 'Good evening!'), 'steps': ('One more step...', 'Have you read this one?', 'Worth the climb!', 'Puff... hello!'), 'square': ('Hello there!', 'Lovely afternoon!', 'Welcome to Kettleton!'),
}
