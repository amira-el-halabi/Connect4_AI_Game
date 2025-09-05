import numpy as np
import heapq
from queue import heappop,heappush

rows=6
cols=7

#i will use numpy library to create the initial board using a 6x7 zeros array 
def create_new_board(rows, columns):
    board=np.zeros((rows, columns) , dtype=int)
    return board


#I will create a function to print the board aka state that is passed to it
#but i will need to use the flip function to rotate the array 180° so that the row 0 is at the bottom, this will simplify later steps when playing
def print_board(board):
    print(np.flip(board, 0))


#i will create a function that returns True if a move is legal, 
#so it checks if the last row of the enterd column is full, if it is, then you cannot place the piece =>illegal move -> False
#if last row is empty=>legal move=>can place piece in entered row=> True
#it also checks if the entered column is within the range of the board
def move_is_legal(board,c):
    if c not in range(cols):
        return False
    else:
        if board[-1][c]==0: #last row -1 is empty
            return True
        else:
            return False
        
        
'''def test_moves(board,r,c,p):
    board[r][c]=p
    return board

b=test_moves(create_new_board(rows,cols),0,0,8)
print_board(test_moves(b,0,1,8))'''

#i will create a function to update the board when a player makes a move
#fisrt it must validate that the move is legal, if it is, it proceeds to placing it in the correct place
#the piece shoud be placed in the lowest empty spot of the specified column, 
#so it checks from the bottom-up if the spot is empty, 
#if so, then i assign the piece to the spot, if not, it checks the spot above it until it reaches the (verified empty) top row
def place_piece(board,c,piece):
    if move_is_legal(board,c)==False:
        #print("The move you're trying to make is illegal, try another one")
        #place_piece(board,c)
        #i will return the board and let the main loop of the game handle reprompting
        return board
    else: #if the move was legal so returned True
        i=0
        while i<rows:
            if board[i][c]==0:
                board[i][c]=piece
                return board
            else:
                i+=1
    return board


#i will create a function to check if any player has successfully connected 4 aka won
def connect_win(board,piece):
    #check for horizontal connection
    for r in range(rows):
        for c in range(cols-3): #7-3=4 so 1st till 3rd column
            #cols-3 so first 4 columns (from column 0 till 3 inclusive) 
            #because these are the ones that can include the starting point of a connection without repeating and going over the same segment twice
            if board[r][c]==piece and board[r][c+1]==piece and board[r][c+2]==piece and board[r][c+3]==piece:
                print("We have a horizontal winner")
                return True

    #check for vertical connection
    for c in range(cols):
        for r in range(rows-3): #same reason as before, i only loop over first 3 rows #6-3=3 so till 3rd row
            if board[r][c]==piece and board[r+1][c]==piece and board[r+2][c]==piece and board[r+3][c]==piece:
                print("We have a vertical winner")
                return True

    #check for diagonal connection bottom left to upper right
    for r in range(0,3): #1st till 3rd row can contain the start of a diagonal connection
        for c in range(0,4): #1st till 4th column
            if board[r][c]==piece and board[r+1][c+1]== piece and board[r+2][c+2]==piece and board[r+3][c+3]==piece:
                print("We have a winner on the diagonal")
                return True
    #check the other diagonal upper left to bottonn right 
    for r in range(0,3): #first till 3rd row
        for c in range(3,7):#4th till last column
            if board[r][c]==piece and board[r+1][c-1]==piece and board[r+2][c-2]==piece and board[r+3][c-3]==piece:
                print("We have a winner on the diagonal")
                return True
                

#now i will create a function that will tel me when the game is over
#it is over when the board is full (regardless of if anyone won)
#or it can be won as soon as one of the players connects 4 (each game ends after one successful connection earning the player a point)
def game_is_over(board):
    if np.any(board==0): #there are still some empty spots, so check if anyone has already won
        if connect_win(board,1)==True or connect_win(board,-1)==True: #someone has won
            return True #so game is over
        return False
    else: #no more empty spots so game over
       return True
    

#now i will use the A* algorithm to search for the smartest next move
#first i will begin by creating an evaluation function to give a score for different board states for how good/bad they are
#if Ai had 2 pieces in sequence=> +1, if human =>-1
#if Ai had 3 pieces in sequence=> +100 (higher benefit) elsif human=>-100 (higher loss for ai)
#if AI won =>+1000 elsof human won=>-1000
def evaluate_board(board):
    score=0
    for r in range(rows):
        for c in range(cols-3): #horizontal potential
            #i must count how many 1s there are 4,3, or 2
            section=board[r, c:c+4] #bcs in check winner i was doing b[r][c], b[r][c+1], b[r][c+2]]...
            result=count_pieces(section)
            #print("RESULT ISSSSSSSSSSS ",result)
            score+=result
    for c in range(cols): #vertical potential
        for r in range(rows-2):
            #count hiw many 1s there are how????
            section=board[r:r+4, c]
            result=count_pieces(section)
            score+=result
    for r in range(0,3): 
        for c in range(0,4): 
                section=[board[r+i, c+i] for i in range (4)]#0 1 2 3 
                result=count_pieces(section)
                score+=result
    for r in range(0,3):
        for c in range(3,7):
            section=[board[r+i, c-i] for i in range(4)]
            result=count_pieces(section)
            score+=result
    return score
            

#this count pieces fct will count how many AI or player pieces (1 or -1) there are in the given 4-spots section
#and based on how many it will assign a value that will be used as the heuristic in A*
def count_pieces(section):
    AI_pieces=np.count_nonzero(np.array(section)==1)
    Player_pieces=np.count_nonzero(np.array(section)==-1)

    if AI_pieces==4:
        return +1000
    elif Player_pieces==4:
        return -1000
    elif AI_pieces==3 and Player_pieces==0: #there are only AI pieces in the section, not blocked by player pieces, otherwise it'd be useless
        return 100
    elif Player_pieces==3 and AI_pieces==0:
        return -100
    elif AI_pieces==2 and Player_pieces==0:
        return 10
    elif Player_pieces==2 and AI_pieces==0:
        return -10
    else:
        return 0
    
    
#now i can create the A* algorithm function
def A_star_algorithm(board):
    priority_queue = []
    g_cost={}
    f_cost={}
    came_from={}

    heappush(priority_queue,(evaluate_board(board),board))
    tup_board=tuple(map(tuple, board)) #i need to change board into a tuple becz a ndarray cannot be the key of a dictionary
    g_cost[tup_board]=0
    f_cost[tup_board]=evaluate_board(board) #since there are no pieces on the board yet the returned score will be 0
    best_move = None
    best_cost = float('-inf') #will be updated and compared to f_cost to decide on the best move

    while priority_queue: #is not empty
        current_f, current_board=heappop(priority_queue)

        if game_is_over(current_board) or connect_win(current_board,1) or connect_win(current_board,-1):
            return best_move
        
        tup_current_board=tuple(map(tuple, current_board))
        
        for c in range(cols): #now i 
            if move_is_legal(current_board, c):
                new_board=place_piece(current_board.copy(), c, 1)
                tup_new_board=tuple(map(tuple, new_board))

                g_would_be=g_cost[tup_current_board]+1 #this would be the cost of the new board
                
                if tup_new_board not in g_cost or g_would_be<g_cost[tup_new_board]:
                    #if we've either never met this state before, or its cost rn is smaller than what it previously was when we did meet her be4
                    #which means i must add it to the priority queue
                    g_cost[tup_new_board]=g_would_be
                    f_cost[tup_new_board]=g_cost[tup_new_board]+evaluate_board(new_board)
                    heappush(priority_queue,(f_cost[tup_new_board],tup_new_board))
                    came_from[tup_new_board]=current_board

                    if f_cost[tup_new_board]>best_cost:
                        best_cost=f_cost[tup_new_board]
                        best_move=c
    return best_move


#now for the part where we actually finally play the game
#i will iterate the turns between player (entering column and checking if legal the placing piece)
#and AI (calling A star algo and placing piece)
def play_game():
    board = create_new_board(rows, cols)
    print_board(board)

    player_piece = -1
    ai_piece = 1
    turn = 0  

    while not game_is_over(board):
        if turn == 0: #player's turn
            c = int(input("Enter a column between 0 and 6: ")) 
            if move_is_legal(board, c):
                board = place_piece(board, c, player_piece)
                print_board(board)
                if connect_win(board,place_piece):
                    print("You win!")
                turn = 1  #switched to AI's turn
            else:
                print("Your target spot must be on the board mate!") #if the move was illegal

        else:
            print("Let me think...")
            ai_move = A_star_algorithm(board) #this is the updated board from player's turn
            if ai_move is not None:
                board = place_piece(board, ai_move, ai_piece)
                print_board(board)
                if connect_win(board,ai_piece):
                    print("AI wins!")
            turn = 0  
    print("Game Over!")
    if connect_win(board,ai_piece):
        print("AI wins!")
    elif connect_win(board,place_piece):
        print("You win!")


play_game()
    