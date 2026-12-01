import nltk

from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

nltk.download('wordnet', quiet=True)

lemmatizer = WordNetLemmatizer()

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    words = word_tokenize(text)
    lemmatized_words = [lemmatizer.lemmatize(word) for word in words]
    print("Original text:", text)
    print("Lemmatized words:", lemmatized_words)
    
    
    
    # The cats are running and jumping quickly in the garden
# The students are studying different subjects in the university
# Birds are flying beautifully in the blue sky
    