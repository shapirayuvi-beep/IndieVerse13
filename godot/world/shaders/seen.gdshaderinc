// what stands between the eye and the traveller turns into a fine sieve, so that they are never lost behind a house or a tree
bool in_the_way(vec3 v, mat4 view, vec2 spot) {
	vec3 p = (view * vec4(walker.xyz + vec3(0.0, 0.75, 0.0), 1.0)).xyz;
	if (v.z < p.z + 0.7) return false;
	float r = distance(v.xy * (p.z / v.z), p.xy);
	float keep = mix(0.07, 1.0, smoothstep(0.8, 1.9, r));
	return fract(52.9829189 * fract(dot(floor(spot), vec2(0.06711056, 0.00583715)))) > keep;
}
