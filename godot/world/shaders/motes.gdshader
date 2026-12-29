shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
// small things in the air, moved here and not one by one: smoke (kind 0), fireflies (kind 1), drifting seeds (kind 2)
#include "res://world/shaders/bend.gdshaderinc"
uniform int kind = 0;
uniform float rise = 3.2;
varying float life;
varying float own;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	own = hash21(at.xz * 13.0 + at.y);
	float t = TIME, size;
	if (kind == 0) {
		life = fract(t * 0.11 + own);
		at += vec3(breeze.x * life * life * 1.5 + sin(t * 0.8 + own * 20.0) * 0.16 * life, life * rise, breeze.y * life * life * 1.5);
		size = mix(0.16, 0.62, life);
	} else if (kind == 1) {
		at += vec3(sin(t * 0.5 + own * 40.0) * 1.2, sin(t * 0.9 + own * 17.0) * 0.45, cos(t * 0.37 + own * 23.0) * 1.2);
		life = 0.5 + 0.5 * sin(t * 1.5 + own * 60.0);
		size = 0.13;
	} else {
		at.xz += breeze.xy * (fract(t * 0.03 + own) * 14.0 - 7.0);
		at.y += sin(t * 0.7 + own * 30.0) * 0.4;
		life = sin(fract(t * 0.03 + own) * 3.14159);
		size = 0.05;
	}
	vec3 v = (VIEW_MATRIX * vec4(bent(at), 1.0)).xyz;
	v.xy += VERTEX.xy * size;
	VERTEX = v;
}
void fragment() {
	float r = length(UV * 2.0 - 1.0);
	if (kind == 0) {
		ALBEDO = mix(vec3(0.86, 0.85, 0.86) * (1.0 - night * 0.6), haze.rgb, 0.25);
		ALPHA = smoothstep(1.0, 0.25, r) * 0.75 * smoothstep(0.0, 0.12, life) * (1.0 - life);
	} else if (kind == 1) {
		ALBEDO = vec3(1.0, 0.86, 0.36);
		ALPHA = (smoothstep(0.32, 0.12, r) + 0.35 * smoothstep(1.0, 0.0, r)) * life * night;
	} else {
		ALBEDO = vec3(0.98, 0.96, 0.88);
		ALPHA = smoothstep(1.0, 0.4, r) * 0.7 * life * (1.0 - night);
	}
}
