"""Narration for the Voynich Manuscript long video: captions per scene and how to say them.
Imported by scenes.py. Facts and sources: see meta.json."""

CAPS = {
    # intro
    'c01': [('In a library at Yale University, there is a handwritten book about 600 years old.', ['Yale', '600']),
            ('Its pages are full of strange plants, charts of the stars, and line after line of writing…', ['plants,', 'stars,', 'writing…']),
            ('…and in more than a century of trying, no one has been able to read it.', ['century', 'no', 'one'])],
    'c02': [('This is the story of the Voynich manuscript…', ['Voynich', 'manuscript…']),
            ("…and what science has, and hasn't, been able to tell us about it.", ['science'])],
    # chapter 1 · the book
    'c03': [("Today it is kept at Yale's rare book library, catalogued as MS 408.", ["Yale's", 'MS', '408.']),
            ('It has about 240 pages of parchment, each about 22 by 16 centimetres.', ['240', 'parchment,']),
            ('Tests show the parchment is calfskin…', ['calfskin…']),
            ('…and making it took the skins of about fourteen or fifteen calves.', ['fourteen', 'fifteen']),
            ('Some pages fold out. One opens into a sheet six panels wide.', ['fold', 'out.', 'six', 'panels'])],
    'c04': [('And then there is the writing.', ['writing.']),
            ('It flows in neat lines, with spaces between what look like words.', ['neat', 'lines,', 'words.']),
            ('But the alphabet matches no known script. A few letters resemble Latin ones…', ['no', 'known', 'script.', 'Latin']),
            ('…most look like nothing else on Earth. Researchers simply call it Voynichese.', ['nothing', 'Voynichese.'])],
    'c05': [('Experts divide the book into six sections, by its pictures.', ['six', 'sections,']),
            ('Plants. Astronomy and astrology. And baths: green pools joined by strange tubes.', ['Plants.', 'Astronomy', 'baths:']),
            ('Then round cosmological charts, and pharmacy pages of herbs and roots.', ['cosmological', 'pharmacy']),
            ('And finally, pages of dense text that may be recipes.', ['recipes.'])],
    'c06': [('The plant section alone has 113 drawings of plants that no one has identified.', ['113', 'identified.']),
            ('They have roots, leaves and flowers, drawn with care. Yet none can be named with confidence.', ['none', 'named'])],
    # chapter 2 · a trail of owners
    'c07': [('So where did it come from? The earliest clues point to Prague, around the year 1600.', ['Prague,', '1600.']),
            ('Prague was home to Emperor Rudolf the Second…', ['Rudolf', 'Second…']),
            ('…a ruler who took a keen interest in the arts and sciences.', ['arts', 'sciences.']),
            ('A later letter claims that Rudolf paid 600 gold ducats for this book.', ['600', 'gold', 'ducats'])],
    'c08': [('On the first page, someone once wrote a name. Later, someone tried to erase it.', ['name.', 'erase']),
            ('But under ultraviolet light, it can still be made out: Jacobus Horčický de Tepenec.', ['ultraviolet', 'Horčický']),
            ("He was a chemist and pharmacist at Rudolf's court, and he died in 1622.", ['chemist', 'pharmacist', '1622.'])],
    'c09': [('By 1637, the book belonged to Georg Baresch, an alchemist in Prague.', ['1637,', 'Baresch,', 'alchemist']),
            ('He could not read it either, and he wrote to a scholar in Rome for help.', ['Rome', 'help.']),
            ('When he died, he left it to his fellow scholar Johannes Marcus Marci.', ['Johannes', 'Marcus', 'Marci.'])],
    'c10': [('In the 1660s, Marci sent the book to Rome, to Athanasius Kircher, a Jesuit scientist.', ['1660s,', 'Rome,', 'Kircher,']),
            ('With it went a letter. It says Emperor Rudolf had paid 600 ducats for the book…', ['letter.', '600', 'ducats']),
            ('…and that some believed its author was Roger Bacon, an English thinker of the 1200s.', ['Roger', 'Bacon,', '1200s.'])],
    'c11': [('Then the trail goes cold, for about two and a half centuries.', ['cold,', 'two', 'half', 'centuries.'])],
    # chapter 3 · the book dealer
    'c12': [('In 1912, a rare book dealer named Wilfrid Voynich was sorting through a chest of old books…', ['1912,', 'Wilfrid', 'Voynich']),
            ('…offered for sale by the Jesuits at the Villa Mondragone, in Frascati, near Rome.', ['Villa', 'Mondragone,', 'Frascati,']),
            ('He bought a group of manuscripts there, and the sale was kept secret.', ['secret.']),
            ("Among them was this book, with Marci's letter still inside it.", ['letter', 'inside'])],
    'c13': [('Voynich was convinced he had found a lost work by Roger Bacon.', ['lost', 'Roger', 'Bacon.']),
            ('In 1921, a scholar named William Newbold announced that he had decoded it.', ['1921,', 'Newbold', 'decoded']),
            ('He claimed it revealed Bacon’s secret discoveries. His method was later shown not to work.', ['not', 'work.'])],
    # chapter 4 · the codebreakers
    'c14': [('Next came the professionals: William and Elizebeth Friedman…', ['William', 'Elizebeth', 'Friedman…']),
            ('…two of the most famous codebreakers of the Second World War era.', ['codebreakers', 'Second', 'World', 'War']),
            ('Even they could not crack it.', ['could', 'not', 'crack']),
            ('William Friedman came to believe it was written in an invented language.', ['invented', 'language.'])],
    'c15': [('Since then, computers have counted its symbols and words.', ['computers']),
            ("Its words follow Zipf's law: a few words are very common, and most are rare…", ["Zipf's", 'law:']),
            ('…just as in human languages.', ['human', 'languages.']),
            ('In 2013, physicists Marcelo Montemurro and Damián Zanette…', ['2013,', 'Montemurro', 'Zanette…']),
            ('…studied how its words are spread through the book.', ['spread']),
            ('They found patterns like those of real languages, with keywords tied to particular sections.', ['real', 'languages,', 'keywords']),
            ('To them, it points to a genuine message, not random gibberish.', ['genuine', 'message,'])],
    # chapter 5 · a modern fake?
    'c16': [('Voynich died in 1930. The book passed to his widow, the novelist Ethel Voynich…', ['1930.', 'Ethel']),
            ('…and after her death, to her friend Anne Nill.', ['Anne', 'Nill.']),
            ('In 1961, Nill sold it to the book dealer H. P. Kraus, for 24,500 dollars.', ['1961,', 'Kraus,', '24,500']),
            ('He listed it at 160,000 dollars. In 1969, he gave it to Yale instead.', ['160,000', '1969,', 'Yale'])],
    'c17': [('Some critics had long wondered whether Voynich himself had faked it.', ['faked']),
            ('In 2009, a team led by Greg Hodgins, at the University of Arizona, put that to the test.', ['2009,', 'Hodgins,', 'Arizona,']),
            ('They cut four tiny samples from four pages, each about one by six millimetres…', ['four', 'samples', 'millimetres…']),
            ('…and measured their carbon-14, which decays at a steady rate once a living thing dies.', ['carbon-14,', 'steady', 'rate'])],
    'c18': [('The answer: the parchment was made between 1404 and 1438.', ['1404', '1438.']),
            ('That rules out Roger Bacon, who lived in the 1200s, and a modern forgery by Voynich.', ['rules', 'out', 'forgery']),
            ('The inks and paints also fit the colours used in the Renaissance.', ['inks', 'paints', 'Renaissance.']),
            ('But the test dates the parchment, not the writing.', ['parchment,', 'writing.']),
            ('Exactly when the text was written is still debated.', ['still', 'debated.'])],
    # chapter 6 · what is it?
    'c19': [('So what is it? A cipher, hiding a known language?', ['cipher,']),
            ('A real language, written in an unknown alphabet? Or an invented one?', ['real', 'unknown', 'invented']),
            ('Some still argue it is a hoax: meaningless text, made to look like writing.', ['hoax:', 'meaningless'])],
    'c20': [('Over the centuries, many people have claimed to have solved it.', ['claimed', 'solved']),
            ('So far, none of those claims has convinced the experts.', ['none', 'convinced'])],
    'c21': [('Today every page has been photographed and put online, free for anyone to study.', ['every', 'page', 'online,', 'free']),
            ('In 2016, Yale also published a full facsimile, so anyone can hold a copy.', ['2016,', 'facsimile,']),
            ('Some six hundred years after someone wrote it…', ['six', 'hundred']),
            ('…and more than a century after it was found again…', ['century']),
            ('…the Voynich manuscript is still waiting for someone who can read it.', ['still', 'waiting', 'read'])],
}

SPOKEN = {
    'In a library at Yale University, there is a handwritten book about 600 years old.':
        'In a library at Yale University, there is a handwritten book about six hundred years old.',
    'Its pages are full of strange plants, charts of the stars, and line after line of writing…':
        'Its pages are full of strange plants, charts of the stars, and line after line of writing...',
    '…and in more than a century of trying, no one has been able to read it.':
        'and in more than a century of trying, no one has been able to read it.',
    "Today it is kept at Yale's rare book library, catalogued as MS 408.":
        "Today it is kept at Yale's rare book library, catalogued as manuscript four oh eight.",
    'It has about 240 pages of parchment, each about 22 by 16 centimetres.':
        'It has about two hundred and forty pages of parchment, each about twenty-two by sixteen centimetres.',
    'But the alphabet matches no known script. A few letters resemble Latin ones…':
        'But the alphabet matches no known script. A few letters resemble Latin ones,',
    '…most look like nothing else on Earth. Researchers simply call it Voynichese.':
        'most look like nothing else on Earth. Researchers simply call it, Voynich-eez.',
    'The plant section alone has 113 drawings of plants that no one has identified.':
        'The plant section alone has a hundred and thirteen drawings of plants that no one has identified.',
    'So where did it come from? The earliest clues point to Prague, around the year 1600.':
        'So where did it come from? The earliest clues point to Prague, around the year sixteen hundred.',
    'A later letter claims that Rudolf paid 600 gold ducats for this book.':
        'A later letter claims that Rudolf paid six hundred gold ducats for this book.',
    'But under ultraviolet light, it can still be made out: Jacobus Horčický de Tepenec.':
        'But under ultraviolet light, it can still be made out: Yakobus Horchitsky, de Teppenets.',
    "He was a chemist and pharmacist at Rudolf's court, and he died in 1622.":
        "He was a chemist and pharmacist at Rudolf's court, and he died in sixteen twenty-two.",
    'By 1637, the book belonged to Georg Baresch, an alchemist in Prague.':
        'By sixteen thirty-seven, the book belonged to Georg Baresh, an alchemist in Prague.',
    'In the 1660s, Marci sent the book to Rome, to Athanasius Kircher, a Jesuit scientist.':
        'In the sixteen sixties, Marchi sent the book to Rome, to Athanasius Kircher, a Jesuit scientist.',
    'With it went a letter. It says Emperor Rudolf had paid 600 ducats for the book…':
        'With it went a letter. It says Emperor Rudolf had paid six hundred ducats for the book,',
    '…and that some believed its author was Roger Bacon, an English thinker of the 1200s.':
        'and that some believed its author was Roger Bacon, an English thinker of the twelve hundreds.',
    'In 1912, a rare book dealer named Wilfrid Voynich was sorting through a chest of old books…':
        'In nineteen twelve, a rare book dealer named Wilfrid Voynich was sorting through a chest of old books,',
    '…offered for sale by the Jesuits at the Villa Mondragone, in Frascati, near Rome.':
        'offered for sale by the Jesuits at the Villa Mondragone, in Frascati, near Rome.',
    "Among them was this book, with Marci's letter still inside it.":
        "Among them was this book, with Marchi's letter still inside it.",
    'In 1921, a scholar named William Newbold announced that he had decoded it.':
        'In nineteen twenty-one, a scholar named William Newbold announced that he had decoded it.',
    'Next came the professionals: William and Elizebeth Friedman…':
        'Next came the professionals: William and Elizabeth Friedman,',
    '…two of the most famous codebreakers of the Second World War era.':
        'two of the most famous codebreakers of the Second World War era.',
    'Voynich died in 1930. The book passed to his widow, the novelist Ethel Voynich…':
        'Voynich died in nineteen thirty. The book passed to his widow, the novelist Ethel Voynich,',
    '…and after her death, to her friend Anne Nill.': 'and after her death, to her friend Anne Nill.',
    'In 1961, Nill sold it to the book dealer H. P. Kraus, for 24,500 dollars.':
        'In nineteen sixty-one, Nill sold it to the book dealer H. P. Krouse, for twenty-four thousand five hundred dollars.',
    'He listed it at 160,000 dollars. In 1969, he gave it to Yale instead.':
        'He listed it at a hundred and sixty thousand dollars. In nineteen sixty-nine, he gave it to Yale instead.',
    'In 2009, a team led by Greg Hodgins, at the University of Arizona, put that to the test.':
        'In two thousand and nine, a team led by Greg Hodgins, at the University of Arizona, put that to the test.',
    'They cut four tiny samples from four pages, each about one by six millimetres…':
        'They cut four tiny samples from four pages, each about one by six millimetres,',
    '…and measured their carbon-14, which decays at a steady rate once a living thing dies.':
        'and measured their carbon fourteen, which decays at a steady rate once a living thing dies.',
    'The answer: the parchment was made between 1404 and 1438.':
        'The answer: the parchment was made between fourteen oh four, and fourteen thirty-eight.',
    'That rules out Roger Bacon, who lived in the 1200s, and a modern forgery by Voynich.':
        'That rules out Roger Bacon, who lived in the twelve hundreds, and a modern forgery by Voynich.',
    'Some six hundred years after someone wrote it…': 'Some six hundred years after someone wrote it,',
    '…and more than a century after it was found again…': 'and more than a century after it was found again,',
    "…and what science has, and hasn't, been able to tell us about it.": "and what science has, and hasn't, been able to tell us about it.",
    '…and making it took the skins of about fourteen or fifteen calves.': 'and making it took the skins of about fourteen or fifteen calves.',
    '…a ruler who took a keen interest in the arts and sciences.': 'a ruler who took a keen interest in the arts and sciences.',
    'In 2013, physicists Marcelo Montemurro and Damián Zanette…': 'In twenty thirteen, physicists Marcelo Montemurro and Damian Zanette,',
    '…studied how its words are spread through the book.': 'studied how its words are spread through the book.',
    "Its words follow Zipf's law: a few words are very common, and most are rare…":
        "Its words follow Zipf's law: a few words are very common, and most are rare,",
    '…just as in human languages.': 'just as in human languages.',
    'When he died, he left it to his fellow scholar Johannes Marcus Marci.': 'When he died, he left it to his fellow scholar Johannes Marcus Marchi.',
    'In 2016, Yale also published a full facsimile, so anyone can hold a copy.': 'In twenty sixteen, Yale also published a full facsimile, so anyone can hold a copy.',
    '…the Voynich manuscript is still waiting for someone who can read it.':
        'the Voynich manuscript is still waiting for someone who can read it.',
}
