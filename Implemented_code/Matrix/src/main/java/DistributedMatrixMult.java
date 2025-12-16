import com.hazelcast.core.Hazelcast;
import com.hazelcast.core.HazelcastInstance;
import com.hazelcast.core.IExecutorService;
import com.hazelcast.map.IMap;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.concurrent.Future;

public class DistributedMatrixMult {

    public static void main(String[] args) throws Exception {
        System.out.println("--- STARTING DISTRIBUTED BENCHMARK SUITE ---");

        HazelcastInstance hz = Hazelcast.newHazelcastInstance();
        IExecutorService executor = hz.getExecutorService("executor");

        int[] sizes = {100, 250, 512, 1024, 2048, 2084};

        for (int N : sizes) {
            System.out.println("\n============================================");
            System.out.println(" RUNNING TEST FOR MATRIX: " + N + " x " + N);
            System.out.println("============================================");

            System.out.println("Generating matrices locally...");
            double[][] matrixA = generateMatrix(N);
            double[][] matrixB = generateMatrix(N);

            IMap<Integer, double[]> distributedB = hz.getMap("matrixB");
            distributedB.clear();

            for (int i = 0; i < N; i++) {
                distributedB.put(i, matrixB[i]);
            }
            System.out.println("Matrix B (" + N + "x" + N + ") uploaded to cluster RAM.");

            List<Future<double[]>> futures = new ArrayList<>();
            long startTime = System.currentTimeMillis();

            for (int i = 0; i < N; i++) {
                MatrixTask task = new MatrixTask(matrixA[i], N);
                futures.add(executor.submit(task));
            }

            double[][] resultC = new double[N][N];
            for (int i = 0; i < N; i++) {
                resultC[i] = futures.get(i).get();
            }

            long endTime = System.currentTimeMillis();
            double durationSeconds = (endTime - startTime) / 1000.0;

            Runtime runtime = Runtime.getRuntime();
            long usedMemoryBytes = runtime.totalMemory() - runtime.freeMemory();
            double usedMemoryMB = usedMemoryBytes / (1024.0 * 1024.0);

            System.out.println("--> [OK] Test " + N + "x" + N + " finished.");
            System.out.println(String.format("--> Time: %.3f seconds", durationSeconds));
            System.out.println("--> Active Nodes: " + hz.getCluster().getMembers().size());
            System.out.println(String.format("--> Memory Used (Master Node): %.2f MB", usedMemoryMB));

            distributedB.destroy();
            matrixA = null;
            matrixB = null;
            resultC = null;
            futures = null;
            System.gc();

            Thread.sleep(2000);
        }

        System.out.println("\n--- ALL BENCHMARKS COMPLETED ---");
        Hazelcast.shutdownAll();
    }

    private static double[][] generateMatrix(int size) {
        double[][] matrix = new double[size][size];
        Random r = new Random();
        for (int i = 0; i < size; i++) {
            for (int j = 0; j < size; j++) {
                matrix[i][j] = r.nextDouble();
            }
        }
        return matrix;
    }
}