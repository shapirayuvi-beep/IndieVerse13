shader_type spatial;
render_mode skip_vertex_transform, diffuse_lambert_wrap, specular_disabled;
// painted by one small picture of the map: red = trodden path, green = sand, blue = metres to the shore (under water), alpha = how high we are
#include "res://world/shaders/bend.gdshaderinc"
uniform sampler2D plan : filter_linear, repeat_disable;
uniform vec4 frame;                 // x, z of the picture's corner; 1 / its size
uniform sampler2D grass_tex : source_color, filter_linear_mipmap;
uniform sampler2D rock_tex : source_color, filter_linear_mipmap;
uniform sampler2D soil_tex : source_color, filter_linear_mipmap;
varying vec3 world;
varying vec3 dir;
void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	dir = NORMAL;
	NORMAL = normalize(mat3(VIEW_MATRIX) * NORMAL);
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	vec2 p = world.xz;
	vec3 d = normalize(dir);
	vec4 m = texture(plan, (p - frame.xy) * frame.zw);
	float n1 = vnoise(p * 2.3), n2 = vnoise(p * 7.1 + 4.0), edge = (n1 - 0.5) * 0.34 + (n2 - 0.5) * 0.22;
	float high = smoothstep(0.6, 1.8, world.y);
	float lg = dot(texture(grass_tex, p * 0.24).rgb, vec3(0.3, 0.6, 0.1));
	vec3 col = meadow(p, high) * mix(0.72, 1.30, smoothstep(0.03, 0.30, lg));
	// the path: warm earth, a darker rim, small stones pressed in
	float path = smoothstep(0.40, 0.56, m.r + edge);
	float rim = smoothstep(0.26, 0.42, m.r + edge) * (1.0 - path);
	vec3 soil = texture(soil_tex, p * 0.21).rgb;
	vec3 earth = mix(vec3(0.42, 0.275, 0.150), vec3(0.56, 0.40, 0.235), n1) * mix(0.8, 1.22, smoothstep(0.02, 0.25, soil.g));
	vec2 cell = floor(p * 1.9), q = fract(p * 1.9) - 0.5;
	float k = hash21(cell + 7.0);
	q -= (vec2(hash21(cell + 2.0), hash21(cell + 5.0)) - 0.5) * 0.45;
	float stone = smoothstep(0.0, -0.04, length(q * vec2(1.0, 1.0 + k * 0.7)) - 0.10 - 0.13 * k) * step(0.55, k);
	earth = mix(earth, vec3(0.43, 0.41, 0.385) * (0.85 + 0.35 * k) * (1.1 - length(q)), stone * 0.85);
	col = mix(col * mix(1.0, 0.74, rim), earth, path);
	// sand, darker and shining where the water has been
	float sand = smoothstep(0.38, 0.55, m.g + edge * 0.6);
	vec3 beach = mix(vec3(0.69, 0.545, 0.34), vec3(0.79, 0.655, 0.43), n1) * mix(0.86, 1.10, smoothstep(0.02, 0.22, soil.g)) * (0.97 + 0.05 * sin(p.y * 9.0 + n1 * 5.0 + vnoise(p * 0.7) * 6.0));
	float under = smoothstep(-0.10, -0.36, world.y);
	col = mix(col, beach, max(sand, under));
	col *= mix(1.0, 0.58, under);
	// where the ground drops, rock with a lip of turf on it
	float steep = smoothstep(0.80, 0.62, d.y + (n2 - 0.5) * 0.12) * smoothstep(-0.30, -0.16, world.y) * (1.0 - sand);
	vec3 r = mix(texture(rock_tex, world.xy * 0.30).rgb, texture(rock_tex, world.zy * 0.30).rgb, step(abs(d.z), abs(d.x)));
	float bed = 0.86 + 0.22 * vnoise(vec2(p.x * 0.6 + p.y * 0.6, world.y * 4.2));
	vec3 cliff = mix(r, vec3(dot(r, vec3(0.33))), 0.55) * vec3(1.98, 1.68, 1.34) * bed * mix(0.62, 1.12, smoothstep(0.0, 1.7, world.y));
	col = mix(col, cliff, steep);
	// rain: everything darker, small pools on the path that show the sky
	float pool = wet.y * path * smoothstep(0.60, 0.70, vnoise(p * 0.9 + 2.0));
	col *= 1.0 - wet.y * (0.16 + 0.14 * path);
	col = mix(col, haze.rgb * 0.75, pool * 0.6);
	float ring = wet.x > 0.02 ? drops(p, TIME) * smoothstep(0.9, 0.98, d.y) : 0.0;
	float air = far_air(world);
	ALBEDO = col * (1.0 - air);
	ROUGHNESS = 1.0;
	EMISSION = haze.rgb * air + haze.rgb * ring * (0.10 + 0.25 * pool);
}
