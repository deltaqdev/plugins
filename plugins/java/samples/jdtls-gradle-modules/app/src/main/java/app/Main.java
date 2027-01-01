package app;

import core.Greeter;

public class Main {
    public static void main(String[] args) {
        int name = new Greeter().greet();
        System.out.println(name);
    }
}
