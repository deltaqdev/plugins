#version 450

#define LIGHTS 4

layout(location = 0) in vec3 normal;
layout(location = 0) out vec4 color;

struct Light {
    vec3 direction;
    float power;
};

uniform Light lights[LIGHTS];

// Lambert term for one light.
float lambert(vec3 n, Light light) {
    return max(dot(n, -light.direction), 0.0) * light.power;
}

void main() {
    float total = 0.1;
    for (int i = 0; i < LIGHTS; ++i) {
        total += lambert(normalize(normal), lights[i]);
    }
    color = vec4(vec3(total), 1.0);
}
