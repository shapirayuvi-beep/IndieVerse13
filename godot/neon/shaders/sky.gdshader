shader_type sky;
// a night that is a ceiling: clouds lit from below, and behind them the net everything here is drawn on
uniform sampler2D grunge : filter_linear_mipmap, repeat_enable;
void sky() {
	vec3 d = EYEDIR;
	float y = max(d.y, 0.0);
	vec3 col = mix(vec3(0.21, 0.06, 0.26), vec3(0.07, 0.055, 0.19), smoothstep(0.0, 0.22, y));
	col = mix(col, vec3(0.018, 0.028, 0.085), smoothstep(0.15, 0.65, y));
	col += vec3(0.03, 0.26, 0.34) * exp(-y * 9.0) * (0.5 + 0.5 * d.x);
	if (!AT_CUBEMAP_PASS && d.y > 0.02) {
		vec2 p = d.xz / (d.y + 0.12);
		float cloud = texture(grunge, p * 0.09 + TIME * 0.0012).r * 0.6 + texture(grunge, p * 0.23 - TIME * 0.002).r * 0.4;
		vec2 g = d.xz / d.y * 3.0 + vec2(0.0, TIME * 0.05), w = fwidth(g), f = abs(fract(g) - 0.5);
		float line = max(smoothstep(0.5 - w.x * 1.6, 0.5, f.x), smoothstep(0.5 - w.y * 1.6, 0.5, f.y)) * (1.0 - smoothstep(0.1, 0.5, max(w.x, w.y)));
		col += vec3(0.12, 0.75, 0.95) * line * 0.42 * smoothstep(0.06, 0.35, y) * smoothstep(0.62, 0.40, cloud);
		vec2 c = floor(g * 3.0);
		float star = step(0.985, fract(sin(dot(c, vec2(12.9, 78.2))) * 43758.5)) * step(length(fract(g * 3.0) - 0.5), 0.22);
		col += vec3(0.7, 0.85, 1.0) * star * 0.5 * smoothstep(0.15, 0.4, y) * smoothstep(0.6, 0.4, cloud);
		col += mix(vec3(0.26, 0.07, 0.26), vec3(0.04, 0.10, 0.2), smoothstep(0.0, 0.5, y)) * smoothstep(0.45, 0.85, cloud) * 0.8;
	}
	if (d.y < 0.0) col = mix(vec3(0.21, 0.06, 0.26), vec3(0.10, 0.03, 0.16), smoothstep(0.0, -0.4, d.y));
	COLOR = col * 0.72;
}
