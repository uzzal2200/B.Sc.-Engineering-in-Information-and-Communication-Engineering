import nltk
from nltk.tokenize import word_tokenize

nltk.download('averaged_perceptron_tagger_eng', quite=True)

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    words = word_tokenize(text)
    pos_tags = nltk.pos_tag(words)
    print("Original text:", text)
    print("POS tags:", pos_tags)
    
    
    
    # The intelligent student solved the difficult problem بسرعة
# She is reading an interesting book in the library
# The quick brown fox jumps over the lazy dog