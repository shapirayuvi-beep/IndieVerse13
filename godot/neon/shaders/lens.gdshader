shader_type canvas_item;
// the last touch: darker corners, a breath of violet in the shadows
void fragment() {
	vec2 e = (UV - 0.5) * vec2(1.0, 0.9);
	COLOR = vec4(0.03, 0.0, 0.09, smoothstep(0.32, 0.78, length(e)) * 0.6);
}
