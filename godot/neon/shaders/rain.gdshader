shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled, blend_add, depth_draw_never, fog_disabled;
// thin long drops in a box round the eye; they take the colours of the signs they fall past
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
uniform float ground = 0.0;      // where it ends; above nought it is a roof, and nothing keeps it off
global uniform float city_rain;
global uniform vec4 city_fall;
varying vec3 tint;
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float own = h2(at.xz * 7.0), high = 11.0 - mod(TIME * (9.0 + own * 3.0) + own * 11.0, 11.0 - ground);
	at.y = high; at.x += high * 0.05;
	vec3 a = (VIEW_MATRIX * vec4(at, 1.0)).xyz, b = (VIEW_MATRIX * vec4(at + vec3(0.03, 0.55, 0.0), 1.0)).xyz, v = mix(a, b, VERTEX.y + 0.5);
	v.x += VERTEX.x * 0.011;
	bool indoors = abs(at.x) > 4.5 && at.y < 14.0 && at.z > -10.8;
	indoors = indoors || (at.x > 8.7 && at.z > -20.7 && at.z < -14.4 && at.y < 6.4);      // nor in our own house
	indoors = (indoors && ground == 0.0) || own > city_rain * 1.1;
	VERTEX = indoors ? vec3(0.0, 0.0, 9.0) : v;
	tint = mix(vec3(0.45, 0.7, 1.0), vec3(1.0, 0.5, 0.8), smoothstep(-3.0, 3.0, at.x + sin(at.z))) + city_fall.rgb * 0.8;
}
void fragment() { ALBEDO = tint * 0.17 * smoothstep(0.0, 0.6, UV.y) * smoothstep(0.5, 0.15, abs(UV.x - 0.5)); }
