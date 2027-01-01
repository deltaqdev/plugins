package demo;

import org.slf4j.LoggerFactory;

public class Main {
    public static void main(String[] args) {
        // A type error that only shows once the dependency is found.
        int name = LoggerFactory.getLogger(Main.class).getName();
        System.out.println(name);
    }
}
