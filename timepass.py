import random 
while True:
    user_input = input("press enter")
    if user_input.lower() == 'exit':
        print("Exiting the game. Goodbye!")
        break
    else:
        print(random.sample("abcdefghijklmnopqrstuvwxyz1234567890", 1)[0])
        
        



