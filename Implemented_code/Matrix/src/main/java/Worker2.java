import com.hazelcast.core.Hazelcast;

public class Worker2 {
    public static void main(String[] args) {
        System.out.println("--- STARTING WORKER NODE ---");
        Hazelcast.newHazelcastInstance();
    }
}