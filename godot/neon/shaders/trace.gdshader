shader_type spatial;
render_mode unshaded, shadows_disabled;
// lines in the road, like the lines of a circuit. u: metres along the line, v: its own time. Small lights run along them
void fragment() {
	float p = fract(UV.x * 0.09 - TIME * 0.12 + UV.y);
	ALBEDO = COLOR.rgb * (0.16 + 1.5 * smoothstep(0.86, 0.985, p) * smoothstep(1.0, 0.99, p));
}
