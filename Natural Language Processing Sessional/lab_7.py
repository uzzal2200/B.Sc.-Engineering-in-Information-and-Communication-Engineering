import nltk
from nltk.tokenize import word_tokenize

from nltk.probability import FreqDist
nltk.download('punkt', quiet=True)

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    words = word_tokenize(text)
    freq_dist = FreqDist(words)
    print("Original text:", text)
    print("Frequency distribution:", freq_dist.most_common())
    
    
    
    # NLP is fun and NLP is powerful and NLP is widely used
# AI is the future and AI is transforming many industries worldwide
# Python is easy and Python is popular and Python is versatile