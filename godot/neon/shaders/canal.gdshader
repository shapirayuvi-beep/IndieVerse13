shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "res://neon/shaders/air.gdshaderinc"
// the canal: dark water with lines of light in it. When we stand at the quay the second eye looks up from its surface
uniform sampler2D below : filter_linear, repeat_disable;
uniform sampler2D grunge : filter_linear_mipmap, repeat_enable;
uniform float mirror_on = 0.0;
varying vec3 world;
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = world.xz;
	float far = length(VERTEX), t = TIME;
	vec2 n = vec2(texture(grunge, p * 0.05 + vec2(t * 0.006, t * 0.01), 3.0).g + texture(grunge, p * 0.13 - vec2(t * 0.014, 0.0), 3.0).g, texture(grunge, p.yx * 0.06 + t * 0.008, 3.0).g + texture(grunge, p.yx * 0.15 + t * 0.012, 3.0).g) - 1.0;
	float f = pow(1.0 - clamp(VIEW.y * 0.0 + dot(normalize(NORMAL + mat3(VIEW_MATRIX) * vec3(n.x, 0.0, n.y) * 0.25), VIEW), 0.0, 1.0), 2.0);
	vec2 at = clamp(vec2(SCREEN_UV.x, 1.0 - SCREEN_UV.y) + n * vec2(0.03, 0.07) / (1.0 + far * 0.06), vec2(0.002), vec2(0.998));
	vec3 up = vec3(0.0);
	for (int i = 0; i < 3; i++) { vec3 one = texture(below, clamp(at + vec2(0.0, (float(i) - 1.0) * 0.012), vec2(0.002), vec2(0.998))).rgb; up += any(isnan(one)) || any(isinf(one)) ? vec3(0.0) : min(one, vec3(3.0)) / 3.0; }
	vec3 plain = mix(city_low.rgb, city_top.rgb, 0.4) * (0.75 + 0.9 * n.x) + vec3(1.0, 0.55, 0.25) * smoothstep(0.35, 0.6, n.x + n.y) * 0.25;
	vec3 deep = mix(vec3(0.006, 0.035, 0.06), vec3(0.03, 0.12, 0.14), city_top.w);
	vec2 g = abs(fract(p * vec2(0.5, 0.5) + n * 0.35 + vec2(0.0, t * 0.03)) - 0.5), w = fwidth(p) * 0.5;                    // the net it is drawn on shows through
	float line = max(smoothstep(0.5 - w.x * 1.5 - 0.012, 0.5, g.x), smoothstep(0.5 - w.y * 1.5 - 0.012, 0.5, g.y)) * smoothstep(0.7, 0.2, max(w.x, w.y) * 6.0);
	vec3 c = deep + mix(plain, up, mirror_on) * (0.30 + 0.62 * f) + vec3(0.05, 0.7, 0.85) * line * (0.10 + 0.16 * city_neon) * (1.0 - 0.7 * f);
	ALBEDO = c * smoothstep(-55.0, -44.0, p.y) + city_low.rgb * 0.8 * (1.0 - smoothstep(-55.0, -44.0, p.y));
}
