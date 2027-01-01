// Draws one triangle with a tint.
struct Uniforms {
    tint: vec4<f32>,
    scale: f32,
};

@group(0) @binding(0) var<uniform> uniforms: Uniforms;

let CORNERS: u32 = 3u;

struct VertexOut {
    @builtin(position) position: vec4<f32>,
};

@vertex
fn vs_main(@builtin(vertex_index) index: u32) -> VertexOut {
    var out: VertexOut;
    let x = f32(i32(index) - 1) * uniforms.scale;
    let y = f32(i32(index & 1u) * 2 - 1);
    out.position = vec4<f32>(x, y, 0.0, 1.0);
    return out;
}

@fragment
fn fs_main() -> @location(0) vec4<f32> {
    if true {
        return uniforms.tint;
    }
    return vec4<f32>(0.0);
}
