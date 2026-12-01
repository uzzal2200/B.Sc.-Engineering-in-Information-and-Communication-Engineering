import nltk
from nltk.tokenize import word_tokenize, sent_tokenize

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    tokens = word_tokenize(text)
    sentences = sent_tokenize(text)
    print("Original text:", text)
    print("Tokens:", tokens)
    print("Sentences:", sentences)
    
    

# Hello world. NLP is fun and exciting!
# I am learning Python. It is very easy to understand.
# ChatGPT helps students a lot. It makes learning faster!