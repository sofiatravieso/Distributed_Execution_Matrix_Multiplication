from mrjob.job import MRJob
from mrjob.step import MRStep
from itertools import combinations
import time
import random
import json

class MRFrequentItemSet(MRJob):
    def steps(self):
        return [
            MRStep(mapper=self.mapper_pairs,
                   reducer=self.reducer_count)
        ]

    def mapper_pairs(self, _, line):
        items = line.strip().split(',')
        items = sorted([item.strip() for item in items if item.strip()])
        
        for pair in combinations(items, 2):
            yield pair, 1

    def reducer_count(self, pair, counts):
        total = sum(counts)
        if total >= 2:
            yield pair, total

def generate_transactions_file(filename, num_transactions=20):
    catalog = ['Milk', 'Bread', 'Beer', 'Diapers', 'Eggs', 'Cola', 'Rice', 'Fruit']
    with open(filename, 'w') as f:
        for _ in range(num_transactions):
            k = random.randint(2, 5)
            items = random.sample(catalog, k)
            f.write(",".join(items) + "\n")

if __name__ == '__main__':
    print("\n===================================================")
    print("FREQUENT ITEM SET (MARKET BASKET ANALYSIS) ")
    print("===================================================")
    
    INPUT_FILE = 'transactions.txt'
    generate_transactions_file(INPUT_FILE, num_transactions=50)
    print("Transaction file generated.")
    
    mr_args = ['-r', 'inline', '-q', INPUT_FILE]
    job = MRFrequentItemSet(args=mr_args)
    
    print("Running market basket analysis...")
    start_time = time.time()
    
    with job.make_runner() as runner:
        runner.run()
        print("\n--- Frequent Pairs Found (Top 5) ---")
        count = 0
        
        for line in runner.cat_output():
            line_str = line.decode('utf-8').strip()
            if not line_str or '\t' not in line_str: continue

            try:
                key_str, value_str = line_str.split('\t', 1)
                key = json.loads(key_str)
                value = json.loads(value_str)
                
                if count < 5: 
                    print(f"Items: {key} \t-> Bought together: {value} times")
                count += 1
            except: continue
            
    end_time = time.time()
    print(f"\n--> Analysis completed in {end_time - start_time:.3f} seconds.")