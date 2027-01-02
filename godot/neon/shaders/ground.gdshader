shader_type spatial;
render_mode specular_disabled;
#include "res://neon/shaders/city.gdshaderinc"
// the wet street. What stands on it is seen in it, through the picture of a second eye below the ground (neon/mirror.gd)
uniform sampler2D below : filter_linear, repeat_disable;
uniform sampler2D grunge : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float mirror_on = 1.0;
varying vec3 world;
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
vec2 ring(vec2 p, float size, float own) {              // rings of falling drops
	p *= size; vec2 c = floor(p), f = fract(p) - 0.5;
	float r = h2(c + own), t = fract(TIME * (0.7 + 0.5 * r) + r * 9.0);
	f -= (vec2(h2(c + 3.0 + own), h2(c + 5.0 + own)) - 0.5) * 0.5;
	float d = length(f), w = sin((d - t * 0.42) * 55.0) * smoothstep(0.07, 0.0, abs(d - t * 0.42)) * (1.0 - t) * step(0.45, r);
	return f / max(d, 0.01) * w;
}
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = world.xz;
	float far = length(VERTEX);
	vec3 g = texture(grunge, p * 0.09).rgb, s = texture(grunge, p * 0.9).rgb;
	bool square = p.y < -11.0 && p.y > -23.4;
	float road = square ? 0.0 : 1.0 - smoothstep(2.58, 2.6, abs(p.x));
	float kerb = square ? 0.0 : smoothstep(0.14, 0.12, abs(abs(p.x) - 2.7));
	vec2 slab = square ? p / 1.2 + vec2(0.5 * mod(floor(p.y / 1.2), 2.0), 0.0) : p / vec2(0.86, 1.1);
	vec2 e = abs(fract(slab) - 0.5), w = fwidth(slab);
	float joint = smoothstep(0.47 - w.x, 0.49, e.x) + smoothstep(0.47 - w.y, 0.49, e.y);
	float stone = 0.75 + 0.4 * h2(floor(slab));
	vec3 c = mix(vec3(0.085, 0.088, 0.13) * stone * (1.0 - 0.6 * clamp(joint, 0.0, 1.0)), vec3(0.03, 0.032, 0.05), road);
	c = mix(c, vec3(0.16, 0.16, 0.21), kerb) * (0.6 + 0.8 * s.g);
	float pool = smoothstep(0.50, 0.66, g.r + 0.12 * s.r - 0.10 * joint * (1.0 - road));          // where water stands
	float way = max(smoothstep(2.3, 0.5, abs(p.x + 0.35 * sin(p.y * 0.7))) * smoothstep(-21.0, -19.0, p.y), smoothstep(5.2, 3.4, length(p - vec2(0.0, -16.0))));      // where everybody walks it is thinner
	float snow = snow_on(vec3(p.x, 0.0, p.y), 1.0, g.r * 0.7 + s.r * 0.5 - 2.3 * way * (0.25 + g.b + 0.5 * s.r) - 0.12 * clamp(joint, 0.0, 1.0));
	c = mix(c, SNOW * (0.72 + 0.35 * s.g) * (1.0 - 0.45 * city_top.w), snow);
	pool *= 1.0 - snow;
	pool *= smoothstep(0.05, 0.5, city_wet + 0.4 * g.r - 0.35);
	float near = smoothstep(26.0, 6.0, far) * step(0.02, city_rain);
	c *= 1.0 + 1.1 * city_top.w + 0.5 * (1.0 - city_wet);
	vec2 n = (ring(p, 1.6, 0.0) + ring(p + 7.3, 2.3, 4.0)) * near * (0.25 + pool);
	vec2 rough_n = (vec2(s.g, texture(grunge, p.yx * 0.9 + 0.3).g) - 0.5) * (1.0 - pool * 0.93);
	vec2 bend = n * 0.022 + rough_n * 0.055 / (1.0 + far * 0.05);
	vec2 at = vec2(SCREEN_UV.x, 1.0 - SCREEN_UV.y) + bend;
	vec3 up = vec3(0.0);
	float blur = mix(mix(0.09, 0.05, city_wet), 0.004, pool), j = h2(FRAGCOORD.xy) - 0.5;
	for (int i = 0; i < 5; i++) {
		float k = (float(i) - 2.0 + j) / 2.0;
		vec3 one = texture(below, clamp(at + vec2(j * blur * 0.12, k * blur), vec2(0.002), vec2(0.998))).rgb;
		up += any(isnan(one)) || any(isinf(one)) ? vec3(0.0) : min(one, vec3(3.0));
	}
	up *= 0.2 * mirror_on;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	ALBEDO = c * mix(1.0, 0.45, pool);
	up *= 1.0 - 0.85 * snow;
	ROUGHNESS = mix(mix(0.55, 0.95, snow), 0.12, pool);
	NORMAL = normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(rough_n.x * 0.5 + n.x * 0.5, 0.0, rough_n.y * 0.5 + n.y * 0.5));
	vec3 shine;
	EMISSION = ALBEDO * lamps(world, vec3(0.0, 1.0, 0.0), vec3(0.0, 1.0, 0.0), 1.0, shine) + up * mix(mix(0.17, 0.30, city_wet), 0.78, pool) * (1.0 - 0.45 * city_top.w * (1.0 - pool)) * (0.45 + 0.65 * f);
}
