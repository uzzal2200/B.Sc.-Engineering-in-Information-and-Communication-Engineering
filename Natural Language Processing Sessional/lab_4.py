import nltk
from nltk.stem import PorterStemmer
from nltk.tokenize import word_tokenize
nltk.download('punkt')
nltk.download('stopwords', quiet=True)

pstemmer = PorterStemmer()

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    words = word_tokenize(text)
    stemmed_words = [pstemmer.stem(word) for word in words]
    print("Original text:", text)
    print("Stemmed words:", stemmed_words)
    
    
    
    # The children are playing happily in the playground
# She was running and jumping very quickly
# He studies hard and worked diligently on projects