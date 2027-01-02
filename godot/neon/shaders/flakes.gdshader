shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never, fog_disabled;
// snow: soft round flakes that sink slowly and drift. They take a little of the colours of the signs they fall past
#include "res://neon/shaders/snow.gdshaderinc"
uniform float ground = 0.0;      // where it ends; above nought it is a roof, and nothing keeps it off
global uniform vec4 city_fall;
varying vec3 tint;
varying float thick;
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float own = h2(at.xz * 7.0), two = h2(at.zx * 5.0 + 2.0), tall = 10.0 - ground, t = mod(TIME * (0.55 + own * 0.5) + two * tall * 3.0, tall);
	at.y = 10.0 - t;
	at.x += 0.5 * sin(TIME * 0.5 + own * 30.0) + 0.16 * sin(TIME * 1.3 + two * 20.0);
	at.z += 0.5 * cos(TIME * 0.4 + two * 30.0);
	bool indoors = abs(at.x) > 4.5 && at.z > -10.8;
	indoors = indoors || (at.x > 8.6 && at.z > -20.7 && at.z < -14.4 && at.y < 6.4) || (at.x < -8.5 && at.z > -27.0);
	indoors = (indoors && ground == 0.0) || own > city_snow.y * 1.05;
	vec3 v = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
	float far = -v.z, size = mix(0.026, 0.066, two) * (1.0 + 0.02 * far);
	thick = smoothstep(1.2, 3.0, far) * smoothstep(0.0, 0.5, t) * smoothstep(tall, tall - 0.3, t) * 0.85;
	VERTEX = indoors || thick <= 0.0 ? vec3(0.0, 0.0, 9.0) : v + vec3(VERTEX.xy * size, 0.0);
	tint = mix(vec3(0.62, 0.78, 1.0), vec3(1.0, 0.74, 0.88), smoothstep(-3.0, 3.0, at.x + 2.0 * sin(at.z))) * 0.72 + city_fall.rgb * 0.8;
}
void fragment() { float r = length(UV - 0.5); ALBEDO = tint; ALPHA = thick * smoothstep(0.5, 0.12, r); }
