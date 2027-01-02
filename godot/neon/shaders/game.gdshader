shader_type spatial;
render_mode unshaded, shadows_disabled;
// the picture of a game on the screen of a machine: the middle of its cover, in fine lines, with the glass round at the edge
uniform sampler2D cover : source_color, filter_linear_mipmap;
uniform vec4 part = vec4(0.0, 0.16, 1.0, 0.56);
void fragment() {
	vec2 drift = vec2(0.0, 0.05 * sin(TIME * 0.22 + part.y * 40.0));
	vec3 c = texture(cover, part.xy + UV * part.zw + drift).rgb;
	float fine = 1.0 - min(1.0, fwidth(UV.y) * 110.0);
	c *= 1.0 - 0.16 * fine * step(0.5, fract(UV.y * 55.0));
	vec2 e = abs(UV - 0.5) * 2.0;
	ALBEDO = (c * 1.3 + 0.02) * (1.0 - 0.45 * pow(max(e.x, e.y), 7.0));
}
