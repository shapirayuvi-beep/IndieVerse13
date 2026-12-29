shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled, shadows_disabled, depth_draw_never;
#include "res://world/shaders/bend.gdshaderinc"
uniform sampler2D plan : filter_linear, repeat_disable;
uniform vec4 frame;
uniform vec3 shallow : source_color = vec3(0.50, 0.80, 0.74);
uniform vec3 deep : source_color = vec3(0.13, 0.42, 0.55);
varying vec3 world;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	NORMAL = normalize(mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0));
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	vec2 p = world.xz, uv = (p - frame.xy) * frame.zw;
	float inside = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
	float off = mix(6.0, texture(plan, uv).b * 6.0, inside);          // metres from the shore
	float t = TIME;
	float a = vnoise(p * 0.9 + vec2(t * 0.16, -t * 0.11)), b = vnoise(p * 1.7 - vec2(t * 0.13, t * 0.19));
	float far = smoothstep(0.1, 3.4, off + (a - 0.5) * 0.7);
	vec3 col = mix(shallow, deep, far);
	// round lines of foam that come in to the shore and melt
	float w = off + (vnoise(p * 1.35 + t * 0.12) - 0.5) * 0.42;
	float line = smoothstep(0.17, 0.10, abs(w - 0.16));
	float run = fract(t * 0.13 + vnoise(p * 0.16) * 0.8);
	float second = smoothstep(0.075, 0.035, abs(w - mix(1.7, 0.2, run))) * smoothstep(0.0, 0.25, run) * smoothstep(0.42, 0.58, b + 0.12);
	float foam = clamp(line + second * 0.75, 0.0, 1.0);
	// a web of light on the shallow bed, and small smiles of sky on the deep
	float web = 1.0 - abs(a + b - 1.0) * 3.4;
	col += vec3(0.16, 0.20, 0.16) * smoothstep(0.55, 1.0, web) * (1.0 - far) * (1.0 - night);
	vec2 g = vec2(p.x * 0.55, p.y * 1.9) + vec2(t * 0.10, a * 0.7);
	float smile = smoothstep(0.90, 0.97, 1.0 - abs(vnoise(g) * 2.0 - 1.0)) * smoothstep(0.50, 0.72, vnoise(p * 0.5 + t * 0.05)) * far;
	vec3 up = haze.rgb;
	float look = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.5);
	col = mix(col, up, clamp(look * 0.38 + smile * 0.5, 0.0, 0.8));
	if (wet.x > 0.02) col = mix(col, vec3(0.86, 0.93, 0.95) * (1.0 - night * 0.55), drops(p * 0.8, t) * 0.6);
	float air = far_air(world);
	ALBEDO = mix(col, vec3(0.93, 0.97, 0.96), foam) * (1.0 - air);
	EMISSION = haze.rgb * air + up * smile * 0.12;
	ALPHA = clamp(max(mix(0.40, 1.0, smoothstep(0.0, 2.2, off)), foam), 0.0, 1.0) * smoothstep(-0.02, 0.05, off + 0.03);
	ROUGHNESS = 0.4;
}
