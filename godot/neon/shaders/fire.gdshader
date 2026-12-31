shader_type spatial;
render_mode unshaded, shadows_disabled;
// a small fire made of squares, in the light the player has chosen. Slow; it never flickers hard
global uniform vec4 city_home;
float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float soft(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = (floor(UV * vec2(28.0, 17.0)) + 0.5) / vec2(28.0, 17.0);
	float h = 1.0 - p.y, x = (p.x - 0.5) * 2.0;
	if (h < 0.0 || h > 1.0) { discard; }
	float n = soft(vec2(p.x * 7.0, h * 4.0 - TIME * 1.3)) * 0.65 + soft(vec2(p.x * 15.0 + 3.0, h * 8.0 - TIME * 2.1)) * 0.35;
	float f = (1.0 - x * x) * 1.05 - h * 1.25 + (n - 0.5) * 0.75;
	vec3 c = mix(vec3(0.05, 0.018, 0.03), city_home.rgb * vec3(1.0, 0.45, 0.35), smoothstep(0.0, 0.12, f));
	c = mix(c, city_home.rgb * 1.5, smoothstep(0.22, 0.3, f));
	c = mix(c, vec3(2.0, 1.75, 1.25), smoothstep(0.5, 0.58, f));
	ALBEDO = c + city_home.rgb * 0.12 * (1.0 - h);
}
