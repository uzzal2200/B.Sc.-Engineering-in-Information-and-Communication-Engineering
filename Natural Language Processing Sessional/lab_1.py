import string 


for i in range(3):
    print(f"Sample {i + 1}")
    text = input("Enter your text: ")
    cleaned = text.lower().translate(str.maketrans('', '', string.punctuation))
    print("Original text:", text)
    print("Cleaned text:", cleaned)


# Hello!!! This is an Example, with lots of PUNCTUATION...
# NLP & AI are growing rapidly in 2026!!!
# Python is AMAZING :) Do you agree???