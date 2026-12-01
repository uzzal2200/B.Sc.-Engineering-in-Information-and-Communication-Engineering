import nltk
from nltk.util import ngrams
from nltk.tokenize import word_tokenize

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    words = word_tokenize(text)
    bigrams = list(ngrams(words, 3))
    print("Original text:", text)
    print("Bigrams:", bigrams)




# I love learning natural language processing techniques
# Machine learning models are very powerful tools today
# Data science and artificial intelligence are closely related fields