
import nltk
from nltk.tokenize import word_tokenize
from nltk import pos_tag, ne_chunk



nltk.download('maxent_ne_chunker', quiet=True)
nltk.download('words', quiet=True)
nltk.download('maxent_ne_chunker_tab', quiet=True)

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    words = word_tokenize(text)
    pos_tags = pos_tag(words)
    ner_tree = ne_chunk(pos_tags)
    print("Original text:", text)
    print("NER tree:", ner_tree)




# Barack Obama was born in Hawaii and became the President of the USA
# Elon Musk is the CEO of Tesla and SpaceX located in California
# Apple Inc is a famous company based in Cupertino, California