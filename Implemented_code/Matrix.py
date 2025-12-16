from mrjob.job import MRJob
from mrjob.step import MRStep
import time
import random
import os
import tracemalloc

class MRMatrixMultiplication(MRJob):
    
    def steps(self):
        return [
            MRStep(mapper=self.mapper_split_and_replicate,
                   reducer=self.reducer_multiply_and_sum)
        ]

    def mapper_split_and_replicate(self, _, line):
        try:
            parts = line.strip().split(',')
            matrix_name = parts[0]
            row = int(parts[1])
            col = int(parts[2])
            val = float(parts[3])
        except (ValueError, IndexError):
            return 

        if val == 0:
            return

        try:
            N = int(os.environ.get('MATRIX_SIZE', 100))
        except:
            N = 100

        if matrix_name == 'A':
            for k in range(N):
                yield (row, k), ('A', col, val)
        elif matrix_name == 'B':
            for i in range(N):
                yield (i, col), ('B', row, val)

    def reducer_multiply_and_sum(self, key, values):
        A_vals = {}
        B_vals = {}
        
        for matrix_source, index, val in values:
            if matrix_source == 'A':
                A_vals[index] = val
            else:
                B_vals[index] = val
                
        result = 0.0
        for j in A_vals:
            if j in B_vals:
                result += A_vals[j] * B_vals[j]
                
        if result != 0:
            yield key, result

def generate_sparse_matrix_file(filename, size, density=0.2):
    with open(filename, 'w') as f:
        for i in range(size):
            for j in range(size):
                if random.random() < density:
                    f.write(f"A,{i},{j},{random.uniform(1.0, 10.0)}\n")
        for i in range(size):
            for j in range(size):
                if random.random() < density:
                    f.write(f"B,{i},{j},{random.uniform(1.0, 10.0)}\n")

if __name__ == '__main__':
    SIZES = [100, 250, 512] 
    INPUT_FILE = 'matrix.txt'
    
    print("===================================================")
    print(" 1. MATRIX BENCHMARKS (MAPREDUCE) ")
    print("===================================================")

    for N in SIZES:
        print(f"\n--- Preparing test {N} x {N} (Density 20%) ---")
        generate_sparse_matrix_file(INPUT_FILE, N, density=0.2)
        print(f"Data generated. Running...")

        mr_args = ['-r', 'inline', '-q', '--cmdenv', f'MATRIX_SIZE={N}', INPUT_FILE]
        job = MRMatrixMultiplication(args=mr_args)

        tracemalloc.start()
        start_time = time.time()
        
        with job.make_runner() as runner:
            runner.run()
            for line in runner.cat_output():
                pass 
        
        end_time = time.time()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        peak_mb = peak / (1024 * 1024)
        duration = end_time - start_time
        
        print(f"--> [OK] Test {N}x{N} finished.")
        print(f"--> Time: {duration:.3f} seconds")
        print(f"--> Peak Memory Used: {peak_mb:.2f} MB")  
        time.sleep(1)   