import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
nltk.download('vader_lexicon', quiet=True)

sia = SentimentIntensityAnalyzer()

for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    scores = sia.polarity_scores(text)
    compund = scores['compound']
    if compund >= 0.05:
        sentiment = "Positive"
    elif compund <= -0.05:
        sentiment = "Negative"
    else:
        sentiment = "Neutral"
        
    print("Scores:", scores)
    print("Sentiment:", sentiment)
    
    
    # I absolutely love this NLP course, it is amazing and very useful!
# This is the worst experience I have ever had, খুব খারাপ লাগছে
# The product is okay, not too good but not too bad either