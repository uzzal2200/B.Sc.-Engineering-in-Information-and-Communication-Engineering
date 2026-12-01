import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize

nltk.download('punkt')
nltk.download('stopwords', quiet=True)

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    words = word_tokenize(text)
    stop_words = set(stopwords.words('english'))
    filtered_words = [word for word in words if word.lower() not in stop_words]
    print("Original text:", text)
    print("Filtered words:", filtered_words)
    
    
    
# This is a very simple sentence for testing
# I am going to the market to buy some fruits
# NLP is used in many real world applications today