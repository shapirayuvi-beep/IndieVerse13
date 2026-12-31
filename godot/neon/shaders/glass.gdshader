shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
void fragment() {
	float rim = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 2.0);
	float shine = smoothstep(0.03, 0.0, abs(fract((SCREEN_UV.x + SCREEN_UV.y * 0.6) * 2.3) - 0.5) - 0.04);
	ALBEDO = COLOR.rgb * (0.025 + 0.16 * rim + 0.02 * shine);
}
