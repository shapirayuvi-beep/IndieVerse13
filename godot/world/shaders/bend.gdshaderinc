// The whole world is flat for the rules of the game. Only here, on the way to the screen, it is laid over a little planet.
// EVERY shader of the world goes through bent(), shadows included, or things would float.
global uniform vec4 bend;        // x, z of the place we look at; how fast the ground falls away: 1 / (2 * radius)
global uniform vec4 walker;      // where the traveller stands, and a reach for the grass
global uniform vec4 haze;        // colour of the air far away (linear)
global uniform float night;      // 0 by day, 1 when lamps are lit
global uniform vec4 breeze;      // direction x, z; strength

vec3 bent(vec3 w) {
	vec2 d = w.xz - bend.xy;
	w.y -= dot(d, d) * bend.z;
	return w;
}

float far_air(vec3 w) {
	return smoothstep(17.0, 46.0, distance(w.xz, bend.xy)) * 0.72;
}

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

float vnoise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x), mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x), f.y);
}

vec3 gust(vec3 w, float amount, float t) {
	float a = vnoise(w.xz * 0.23 - breeze.xy * t * 0.7);
	float b = sin(t * 2.1 + w.x * 1.7 + w.z * 1.3);
	return vec3(breeze.x, -0.12, breeze.y) * amount * breeze.z * (a * 1.3 - 0.25 + 0.22 * b);
}

// two greens of the meadow, the same for the ground and for every blade on it
vec3 meadow(vec2 p, float high) {
	float a = vnoise(p * 0.17 + 3.1), b = vnoise(p * 0.61 + 9.7);
	vec3 c = mix(vec3(0.135, 0.285, 0.062), vec3(0.262, 0.408, 0.082), smoothstep(0.2, 0.85, a * 0.7 + b * 0.35));
	return mix(c, vec3(0.20, 0.37, 0.115), high * 0.6);
}
