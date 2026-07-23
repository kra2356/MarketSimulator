import random
import statistics

class Stock:
    """ Create and store stock specific information """

    def __init__(self,ticker,name,price,beta,outstanding,volume,prev_close):
        # Ticker Name 
        self.ticker = ticker 
        # Full Company Name
        self.name = name 
        # Current Trading Price
        self.price = price 
        # Stock Beta (Measure of Relative Systematic Risk)
        self.beta = beta 
        # Total Outstanding Common Stock Quantity
        self.outstanding = outstanding 
        # Volume Traded in Current Day 
        self.volume = volume 
        # Closing Price of Previous Day
        self.prev_close = prev_close 
        # History of Closing Prices 
        self.price_history = [prev_close] # Keep track of closing prices


class Transaction:
    """ Store information from stock market transaction """
    def __init__(self,stock:Stock,quantity,day):
        self.ticker = stock.ticker
        self.name = stock.name
        self.price = stock.price
        # Quantity: Buying: +   Selling: -
        self.quantity = quantity
        # Day Number of Simulation
        self.day = day


class MarketEnvironment:
    """ Simulate overall market movement"""
    def __init__(self):

        # Current Direction Market Trending
        self.current_drift = 0
        # Day number of Simulation
        self.day_counter = 0

    def simulate_mkt_return(self):
        """ Simulate market movement & daily return by generating a new general market direction every 2 to 5 days
        and then adding random noise to improve realism. """

        # Increment Day Counter (because will call between days)
        self.day_counter +=1

        # Start drifting a new direction between every 2 to 5 days 
        if self.day_counter % random.randint(2, 5) == 0:

            # Set the new current drift from normal distribution with mean of 0 and standard deviation 0.003 
            # (Helps weight so that market returns tend to be around the mean versus completely randomly generated)
            self.current_drift = random.gauss(0, 0.003)

        # Daily noise added for realism
        # Select return from normal distribution with drift as mean and standard deviation of 0.0006
        daily_market_return = random.gauss(self.current_drift,0.006)
        
        return daily_market_return
    

class StockMarket:
    """ Simulate, display, process and analyze a small scale stock market and its transactions"""

    def __init__(self):
        # Systematic Market Return (Arbitrary Starting Value)
        self.daily_market_return = 0.005
        # Day counter of simulation 
        self.day_number = 0
        # Dictionary of various stocks in market
        self.market = {}
        # Record of all transactions in market
        self.transactions=[]
    

    def __str__(self):
        return f"Day {self.day_number}. The Market moved {self.daily_market_return:.2%} overnight. Get trading!"
    

    def add_stock(self,ticker,name,price,beta,outstanding,volume,prev_close):
        """ Add stock object into the market """
        self.market[ticker] = Stock(ticker,name,price,beta,outstanding,volume,prev_close)


    def display_stocks(self):
        """ Display table of all stocks and related information currently in the market"""
        print("=" * 105)
        print(" " * 40 + "STOCK MARKET OVERVIEW")
        print("=" * 105)
        print(f"{'Ticker':<8} | {'Name':<22} | {'Price':>10} | {'Beta':>5} | {'Quantity Out.':>14} | {'Trading Vol.':>10} | {'Prev. Close Price':>12}")
        print("-" * 105)

        for listing in self.market.items():
            stock = listing[1]
            print(f"{stock.ticker:<8} | {stock.name:<22} | ${stock.price:>9.2f} | {stock.beta:>5.2f} | {stock.outstanding:>14,.0f} | {stock.volume:>10,.0f} | ${stock.prev_close:>11.2f}")
        print("="*105+"\n")


    def process_transaction(self,transaction:Transaction):
        """ Add transaction instance to market transaction history for audit purposes. Then find the related stock, 
            update its daily traded volume, and update its price. Price is adjusted upwards or downards depending
            on if the stock was bought or sold as well as the relative volume of the transaction to total quantity.
            A base change 0f 0.1% per transaction is used and the impact of each sale is scaled up for  
            visibility and simplication purposes.
        """
        # Store transaction for market history purposes
        self.transactions.append(transaction)

        # Find stock
        affected_stock = self.market[transaction.ticker] 

        # Update Daily Volume
        affected_stock.volume += abs(transaction.quantity)

        # Adjust stock price from trade #

        # Calculate fraction of total shares traded
        # Multiply outstanding by 15 so that effects are visible in simplified model
        impact = (abs(transaction.quantity) / affected_stock.outstanding )*15

        # Set base price change (Simplification)
        base_change = 0.001 
        
        # Adjust price % change by the relative size of transaction
        adjusted_change = base_change + (impact) 

        # Scenario 1: Buyer Initiated Trade: Adjust Price Up
        if transaction.quantity >0:
            new_price = affected_stock.price*(1+adjusted_change)
                
        # Scenario 2: Seller Initiated Trade: Adjust Price Downward
        else:
            new_price = affected_stock.price*(1-adjusted_change)

        # Ensure new price is positive
        affected_stock.price = max(new_price,0.01) 

        # Summarize Transaction 
        if transaction.quantity >0:
            print(f"{transaction.quantity} shares of {transaction.ticker} purchased at ${transaction.price:.2f} each.")
        else:
            print(f"{abs(transaction.quantity)} shares of {transaction.ticker} sold at ${transaction.price:.2f} each.")
        print(f"Updated market price: ${affected_stock.price:.2f}\n")


    def execute_random_transactions(self,n):
        """ Simulate n (up to 100) random stock market transactions. Randomly select a stock and generate a 
            reasonable quantity then create and process each transaction.
        """
        # Limit Simulation Size
        if n >100:
            n=100

        # Create n transactions
        for i in range(n):

            # Randomly select ticker of one of the stocks on exchange
            selected_ticker = list(self.market.keys())[random.randint(0,len(self.market)-1)]
            selected_stock = self.market[selected_ticker]

            # Randomly generate some small percentage of total outstanding for transaction
            fraction = random.uniform(0.000001, 0.001)

            # Randomly decide if this is a sale or purchase
            if random.random() < 0.5:
                fraction *=-1
            
            # Calculate quantity
            quantity = int(selected_stock.outstanding * fraction )

            # Create transaction instance
            sim_transaction = Transaction(selected_stock,quantity,self.day_number)

            # Process Transaction
            self.process_transaction(sim_transaction)

        print(f"{n} Transactions Simulated\n")


    def increment_day(self,marketEnvironment:MarketEnvironment):
        """ Move to next market day by recording and saving each stock's closing price, adding overnight market drift
         to set the new open price """

        # Generate the market return for the overnight period
        self.daily_market_return = marketEnvironment.simulate_mkt_return()

        for listing in self.market.items():
            stock = listing[1]

            #1. Record today's closing price (AFTER trades) 
            stock.price_history.append(stock.price)

            #2. Save it as prev_close for displaying
            stock.prev_close = stock.price

            # Apply overnight market drift to set tommorrow's open price
            stock.price = stock.price * (1+self.daily_market_return * stock.beta)

            # Reset Volume Counter
            stock.volume = 0

        # Increment Day Counter
        self.day_number +=1

        # Print New Day Info
        print(self)

    def merge(self, numbers, left, mid, right):
        """ Perform a reversed merge sort by taking a left and right partition of list and taking the 
            larger of the two sorted partitions repeatedly
        """

        merged_size = right - left + 1   
        # Temporary list for merged numbers
        merged_numbers = [] 
        
        # Inititalize starting pointers 
        left_pos = left      #  Initialize left partition position
        right_pos = mid + 1  #  Initialize right partition position
    
        # Add the largest element from each side to merged numbers 

        # Check that neither side has ran out of values
        while left_pos <= mid and right_pos <= right:
           # Add left and increment if larger
           if numbers[left_pos][1] >= numbers[right_pos][1]: 
               merged_numbers.append(numbers[left_pos])
               left_pos = left_pos + 1

           else:
                # Right is larger
                merged_numbers.append(numbers[right_pos])
                right_pos = right_pos + 1

        # If code reaches here, one of the partitions is empty 

        #  If left partition is not empty, add rest of its elements
        while left_pos <= mid:
            merged_numbers.append(numbers[left_pos])
            left_pos = left_pos + 1

        #  If right partition is not empty, add rest of its elements
        while right_pos <= right:
            merged_numbers.append(numbers[right_pos])
            right_pos = right_pos + 1

        #  Move merge number results over to numbers list
        for i in range(len(merged_numbers)):
            numbers[left+ i] = merged_numbers[i]


    def merge_sort(self,numbers, left_i, right_i):
        """ Recursively sort inputted list of tuples by repeatedly splitting, 
            then merging to sort."""
        
        if left_i < right_i:
            # Find the middle index
            mid = (left_i + right_i) // 2  #  find the middle index
        
            # Recursively sort left and right partitions
            self.merge_sort(numbers, left_i, mid) 

            self.merge_sort(numbers, mid + 1, right_i) 
        
    #  Merge left and right partition in sorted order
            self.merge(numbers, left_i, mid, right_i)


    def find_top_performing_stocks(self):
        """ Calculate daily return (percent change) in each stock price from previous close. 
            Then utilize merge sort to sort and display the day's top performing stocks.For end of 
            day use only"""
        
        changes = []

        # Calculate percent change for each stock
        for listing in self.market.items():
            # Get stock item out of tuple
            stock = listing[1]

            # (Close Today - Close Yesterday) / Close Yesterday 
            perc_change = (stock.price - stock.prev_close) / stock.prev_close
            changes.append((stock.ticker,perc_change)) 

        # Merge Sort to Find Top Performers
        self.merge_sort(changes,0,len(changes)-1)

        # Display Top Performers
        print()
        print("=" * 40)
        print(" " * 10 + "TOP PERFORMING STOCKS TODAY")
        print("=" * 40)
        print("By % change from previous day")
        print() 
        n=1
        for ticker, change in changes:
            print(f"{n}: {ticker}: {change:.2%}")
            n+1


    def sort_by_daily_volume(self):
        """ Display the stocks merge sorted by highest volume traded in the day. Meant for end of day use only."""
        volume_list=[]
        
        # Get volume for each stock
        for listing in self.market.items():
            stock = listing[1]
            volume_list.append((stock.ticker,stock.volume))
        
        # Sort by volume 
        self.merge_sort(volume_list,0,len(volume_list)-1)

        # Display Top Performers
        print()
        print("=" * 40)
        print(" " * 10 + "MOST TRADED STOCKS TODAY")
        print("=" * 40)
        print("By volume traded")
        print()
        n=1
        for ticker, volume in volume_list:
            print(f"{n}: {ticker}: {volume}")
            n+=1

    def find_most_volatile(self):
        """ Display most volatile stock by calculating daily returns across all simulation days for each stock, then
            finding their respective standard deviations. Merge sort and display results."""

        volatility_list=[]

        for listing in self.market.items():
            stock = listing[1]
            returns=[]

            # Compute historical returns as % change between closing prices
            if len(stock.price_history) > 2: 
                for i in range(len(stock.price_history)-1):
                    return_val = (stock.price_history[i+1] - stock.price_history[i])/stock.price_history[i]
                    returns.append(return_val)

            # Calculate Today's Return
            returns.append((stock.price - stock.prev_close)/ stock.prev_close)


            #Calculate Standard Deviation for Returns
            volatility = statistics.stdev(returns)
            
            # Add Stock and volatility to list
            volatility_list.append((stock.ticker,volatility))
        
        # Sort by volatility
        self.merge_sort(volatility_list,0,len(volatility_list)-1)

        #Display Results
        print()
        print("=" * 40)
        print(" " * 10 + "MOST VOLATILE STOCK")
        print("=" * 40)
        print(f"Based on daily returns from {self.day_number+1} days")
        print()
        n=1
        for ticker, volatility in volatility_list:
            print(f"{n}: {ticker}: {volatility:.2%}")
            n+=1

 


def main():
    # Prepare Market: Data pulled 11/14/2025
    stockMarket = StockMarket()
    env = MarketEnvironment()
# price, beta, outstanding, volume, closed, 
    stockMarket.add_stock('AAPL', "Apple Inc",272.41, 1.11,14948500e3,0, 272.95)
    stockMarket.add_stock('TNDM', "Tandem Diabetes Care", 18.61, 1.74, 66766.75e3, 0, 17.53)
    stockMarket.add_stock('ABT',  "Abbott Laboratories", 130.62, 0.72, 1740561e3, 0,129.26)
    stockMarket.add_stock('AMZN', "Amazon.com Inc",234.69, 1.37,10616250e3, 0, 237.58)
    stockMarket.add_stock('MSFT', "Microsoft Corporation",510.18, 1.07,7433000e3, 0, 503.29)
    stockMarket.add_stock('TSLA', "Tesla Inc",404.35, 1.87, 3220250e3, 0, 401.99)
    stockMarket.add_stock('GOOGL',"Alphabet Inc",276.41 ,1.08,12259500e3, 0, 278.57)
    stockMarket.add_stock('NVDA', "NVIDIA Corporation",190.17, 2.27, 24457500e3, 0, 186.86)
    stockMarket.add_stock('META', "Meta Platforms Inc",609.46, 1.27, 2522000e3, 0, 609.89)
    stockMarket.add_stock('JPM', "JPMorgan Chase & Co.", 303.61, 1.08, 2801900e3, 0, 309.48)
    stockMarket.add_stock('V', "Visa Inc.",330.02, 0.82, 1714000e3, 0,336.08)
    stockMarket.add_stock('TGT',"Target Co.", 89.90, 1.12, 456000e3, 0, 90.62)
    stockMarket.add_stock('KO', "Coca-Cola Company", 71.16, 0.40, 4303750e3, 0, 71.07)
    stockMarket.add_stock('PFE',"Pfizer Inc.", 25.06, 0.43, 5678250e3, 0, 25.79)
    stockMarket.add_stock('BA', "Boeing Co.", 194.52, 1.17, 752500e3, 0, 194.58)

    # Print Start of Day Message
    print('Welcome to Market Simulator:')
    print(stockMarket)

    ### User Interface ###

    choice=""
    # Print Menu
    while choice != 5:
        print('='*30)
        print("       MARKET SIMULATOR       ")
        print('='*30)
        print("1. View All Stocks")
        print("2. Add a Manual Transaction")
        print("3. Generate Random Transactions")
        print("4. End Trading Day & View Analytics")
        print("5. Save & Exit")
        print('='*30)
        choice = input("Enter the number of your choice: ")
        print('\n')

       # View All Stocks
        if choice == "1":
            stockMarket.display_stocks()

        # Add Manual Transaction
        elif choice =="2":
            while True:
                # Check for valid ticker name
                ticker_input = input('Enter the ticker name for the stock: ')
                if ticker_input in stockMarket.market:
                    break
                else:
                    print('Invalid ticker, please try again')  

            while True:
                # Get a numeric and non-zero quantity
                quantity_input = input('How many stock? Enter a positive value for purchasing or negative for selling: ')
                print('\n')
                try:
                    quantity_input = int(quantity_input)
                    if quantity_input != 0:
                        break
                    else:
                        print('Invalid number,try again')
                except ValueError:
                    print("Invalid number, try again")

            # Create & Process Transaction Based on Entered Information
            new_transaction = Transaction(stockMarket.market[ticker_input],quantity_input,stockMarket.day_number)
            stockMarket.process_transaction(new_transaction)
           
        # Generate Random Transactions
        elif choice =="3":
            while True:
                count_input = input("How many transactions, from 1 to 100, would you like to simulate?: ")
                if count_input.isdigit():
                    count_input = int(count_input)
                    if 1 <= count_input <= 100:
                        break
                else:
                    print("Invalid quantity, please try again")

            # Execute entered amount of randomly generated transactions
            stockMarket.execute_random_transactions(count_input)

        # End Trading Day and show analytics 
        elif choice == "4":
            stockMarket.find_top_performing_stocks()
            print('\n')
            stockMarket.sort_by_daily_volume()
            print('\n')
            if stockMarket.day_number >=2:
                stockMarket.find_most_volatile()
            else:
                print("Not enough days have passed to calculate volatility yet.")
            print('\n')

            day_input = input("Would you like to move to the next day?: Type Y for Yes or N for No: ")
            print('\n')
            if day_input == 'Y':
                    # Move to the next day
                stockMarket.increment_day(env)
            elif day_input == "N":
                choice = 5
                continue


        elif choice == "5":
            break 

        else:
            print('Invalid Choice. Try Again!')

    # Message for closing     
    print("Thank you for visiting!")

main()