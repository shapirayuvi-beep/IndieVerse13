shader_type sky;
render_mode disable_fog;
uniform vec3 top : source_color = vec3(0.3, 0.55, 0.85);
uniform vec3 low : source_color = vec3(0.8, 0.9, 0.95);
uniform float stars = 0.0;
uniform float clouds = 0.0;
uniform float rainbow = 0.0;
float h(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y); }
void sky() {
	vec3 d = EYEDIR;
	float a = atan(d.x, d.z);
	COLOR = mix(low, top, smoothstep(-0.40, 0.08, d.y));        // the planet is so small that we look down past its edge into the sky
	// slow heaps of cloud that lie round the planet
	vec2 o = normalize(d.xz);                    // round the whole circle without a seam
	float y = d.y * 9.0, t = TIME * 0.006;
	float puff = n(vec2(o.x * 4.2 + t, y * 1.2 + o.y * 1.5)) * 0.55 + n(vec2(o.y * 9.0 + o.x * 5.0, y * 3.0 + 7.0 - t)) * 0.28 + n(vec2(o.x * 23.0 + 2.0, y * 7.0 + o.y * 9.0)) * 0.17;
	float heap = smoothstep(0.50 - 0.22 * clouds, 0.60 - 0.12 * clouds, puff) * smoothstep(-0.60, -0.30, d.y);
	COLOR = mix(COLOR, mix(low, vec3(1.0, 0.98, 0.95) * max(low.r, max(low.g, low.b)), 0.75), heap * mix(0.85, 0.35, stars));
	vec2 g = vec2(a * 26.0, d.y * 26.0), i = floor(g), f = fract(g) - 0.5;
	float k = h(i);
	f -= (vec2(h(i + 3.0), h(i + 8.0)) - 0.5) * 0.7;
	COLOR += vec3(1.0, 0.95, 0.85) * stars * step(0.72, k) * smoothstep(0.02 + 0.07 * (k - 0.72), 0.0, length(f)) * (0.75 + 0.25 * sin(TIME * (1.0 + k * 2.0) + k * 90.0));
	// a big quiet neighbour with a ring, low over the edge
	vec3 pd = normalize(vec3(-0.34, -0.20, -1.0));
	vec3 r = normalize(cross(pd, vec3(0.0, 1.0, 0.0))), u = cross(r, pd);
	vec2 q = vec2(dot(d, r), dot(d, u)) * step(0.0, dot(d, pd)) + (1.0 - step(0.0, dot(d, pd))) * 9.0;
	float disc = smoothstep(0.090, 0.087, length(q));
	vec3 pc = mix(vec3(0.95, 0.74, 0.55), vec3(0.85, 0.52, 0.45), smoothstep(-0.07, 0.07, q.x * 0.6 - q.y + 0.012 * sin(q.y * 90.0)));
	COLOR = mix(COLOR, mix(low, pc, 0.45 + 0.3 * stars), disc * 0.85);
	vec2 e = vec2(q.x * 0.94 + q.y * 0.34, (q.y * 0.94 - q.x * 0.34) * 4.2);
	float ring = smoothstep(0.013, 0.006, abs(length(e) - 0.155)) * (1.0 - disc * step(0.0, e.y));
	COLOR = mix(COLOR, vec3(0.98, 0.90, 0.76), ring * 0.55);
	if (rainbow > 0.0) {
		float ra = distance(d, normalize(vec3(0.42, -0.52, -1.0))), k = (ra - 0.40) / 0.075;
		vec3 band = clamp(vec3(1.6 - abs(k - 0.95) * 3.2, 1.35 - abs(k - 0.55) * 3.0, 1.5 - abs(k - 0.18) * 3.4), 0.0, 1.0);
		COLOR += band * rainbow * 0.30 * smoothstep(0.0, 0.1, k) * smoothstep(1.2, 0.95, k);
	}
}
