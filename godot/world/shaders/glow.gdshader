shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled;
// windows, lamps and embers: pale glass by day, warm light in the evening
#include "res://world/shaders/bend.gdshaderinc"
#include "res://world/shaders/seen.gdshaderinc"
uniform float always = 0.0;
varying vec3 world;
varying vec3 c;
void vertex() {
	c = COLOR.rgb;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX = (VIEW_MATRIX * vec4(bent(world), 1.0)).xyz;
}
void fragment() {
	if (in_the_way(VERTEX, VIEW_MATRIX, FRAGCOORD.xy)) discard;
	float on = max(always, night);
	vec3 day = mix(vec3(0.20, 0.27, 0.30), haze.rgb, 0.35);
	float flick = 0.94 + 0.06 * sin(TIME * 7.0 + world.x * 3.0) * always;
	ALBEDO = mix(day, c * c * 1.25 * flick, on);
}
