shader_type spatial;
render_mode skip_vertex_transform, unshaded, shadows_disabled;
// small cubes in the air: leaves of the pixel tree that fall, bits of light that rise
uniform float falls = 1.0;
uniform float leaves = 0.0;      // these come from the tree and have the colours of the season
global uniform vec4 city_leaf_a;
global uniform vec4 city_leaf_b;
uniform float high = 5.0;
uniform vec4 one : source_color = vec4(1.0);
uniform vec4 two : source_color = vec4(1.0);
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
varying vec3 tint;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float own = h2(at.xz * 3.0 + 0.7), t = fract(TIME * (0.05 + 0.05 * own) + own * 7.0), y = falls > 0.5 ? 1.0 - t : t;
	at.x += sin(TIME * 0.6 + own * 20.0) * 0.5 * (falls > 0.5 ? t * 1.6 : 0.3);
	at.z += cos(TIME * 0.5 + own * 30.0) * 0.4 * (falls > 0.5 ? t : 0.3);
	at.y += y * high;
	float a = TIME * (0.6 + own) + own * 9.0, s = mix(0.035, 0.085, own) * smoothstep(0.0, 0.08, t) * smoothstep(1.0, 0.85, t);
	s *= smoothstep(1.5, 5.0, length((VIEW_MATRIX * vec4(at, 1.0)).xyz));
	vec3 v = VERTEX * s;
	v.xz = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * v.xz;
	v.yz = mat2(vec2(cos(a * 0.7), sin(a * 0.7)), vec2(-sin(a * 0.7), cos(a * 0.7))) * v.yz;
	VERTEX = (VIEW_MATRIX * vec4(at + v, 1.0)).xyz;
	tint = mix(mix(one.rgb, two.rgb, own), mix(city_leaf_a.rgb, city_leaf_b.rgb, 0.35 + 0.65 * own) * 1.7, leaves * city_leaf_a.w) * (0.7 + 0.6 * abs(normalize(v).y));
}
void fragment() { ALBEDO = tint; }
