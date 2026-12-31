shader_type spatial;
render_mode unshaded, shadows_disabled;
// everything that shines in the player's own light: the ring round the door, the lamps of cloth, thin lines. u: how strong, v: when it breathes
global uniform vec4 city_home;
void fragment() {
	float k = UV.x * (0.95 + 0.05 * sin(TIME * 0.7 + UV.y * 6.283)), core = clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	ALBEDO = mix(city_home.rgb, vec3(dot(city_home.rgb, vec3(0.33)) * 1.3), 0.25 * core) * k * (0.7 + 0.45 * core) + vec3(0.03, 0.03, 0.04);
}
