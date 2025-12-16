import com.hazelcast.core.HazelcastInstance;
import com.hazelcast.core.HazelcastInstanceAware;
import com.hazelcast.map.IMap;
import java.io.Serializable;
import java.util.concurrent.Callable;

public class MatrixTask implements Callable<double[]>, Serializable, HazelcastInstanceAware {

    private final double[] rowA;
    private final int matrixSize;
    private transient HazelcastInstance hazelcastInstance;

    public MatrixTask(double[] rowA, int matrixSize) {
        this.rowA = rowA;
        this.matrixSize = matrixSize;
    }

    @Override
    public void setHazelcastInstance(HazelcastInstance hazelcastInstance) {
        this.hazelcastInstance = hazelcastInstance;
    }

    @Override
    public double[] call() throws Exception {
        IMap<Integer, double[]> matrixBMap = hazelcastInstance.getMap("matrixB");
        double[][] localMatrixB = new double[matrixSize][];

        for (int i = 0; i < matrixSize; i++) {
            localMatrixB[i] = matrixBMap.get(i);
        }

        double[] resultRow = new double[matrixSize];

        for (int j = 0; j < matrixSize; j++) {
            double sum = 0;
            for (int k = 0; k < matrixSize; k++) {
                double[] rowB_k = localMatrixB[k];
                if (rowB_k != null) {
                    sum += rowA[k] * rowB_k[j];
                }
            }
            resultRow[j] = sum;
        }
        return resultRow;
    }
}