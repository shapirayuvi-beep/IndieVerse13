// The light of all lamps that never move, worked out once by tools/make_neon.py (light): two pictures in space, one for signs, one for lamps and windows.
// Their alphas hold, with a third picture, where the light comes from. This way a hundred lamps cost as much as one.
uniform sampler3D lamp_neon : filter_linear, repeat_disable;
uniform sampler3D lamp_warm : filter_linear, repeat_disable;
uniform sampler3D lamp_way : filter_linear, repeat_disable;
uniform vec3 lamp_from = vec3(0.0);
uniform vec3 lamp_size = vec3(1.0);
global uniform float city_neon;            // how strongly the signs burn, 0 to 1
global uniform float city_windows;         // the same for lamps and windows
global uniform float city_wet;             // 0 dry ground, 1 puddles
global uniform float city_rain;            // what is falling now
global uniform vec4 city_core;             // the light in the square: colour, times how well it burns; w: nothing
global uniform vec4 city_home;             // the light the player has chosen for the house
global uniform vec4 city_low;              // the air between the towers, far away
global uniform vec4 city_top;              // the sky above. w: how much of it is day
global uniform vec4 city_fall;             // what falls from the sky into the streets, by day
global uniform vec4 city_sun;              // the sun, colour times strength
global uniform vec4 city_sun_way;          // where it stands. w: a clock of our own, in seconds

// what falls on a face that looks along n (all in the world); shine: what a smooth face gives back
vec3 lamps(vec3 at, vec3 n, vec3 view, float rough, out vec3 shine) {
	vec3 q = (at + n * 0.12 - lamp_from) / lamp_size;
	vec4 warm = texture(lamp_warm, q);       // its alpha: lamps of the house
	vec3 light = texture(lamp_neon, q).rgb * city_neon + warm.rgb * city_windows + warm.a * city_home.rgb;
	vec4 far_way = texture(lamp_way, q);
	vec3 way = far_way.xyz;                  // and in its alpha: how much of the sky one sees from here
	float open = far_way.a;
	float one = length(way);
	vec3 d = way / max(one, 0.001);
	float k = max(dot(n, d), 0.0);
	vec3 c = vec3(0.0, 1.35, -16.0) - at;    // the core moves and grows, so it is counted here
	float far = length(c), fade = max(1.0 - pow(far / 10.0, 4.0), 0.0);
	vec3 core = city_core.rgb * fade * fade / max(far, 0.5) * (0.15 + 0.85 * max(dot(n, c / far), 0.0));
	float hard = exp2(8.0 * (1.0 - rough) + 1.0);
	shine = light * one * pow(max(dot(reflect(-view, n), d), 0.0), hard) * (1.0 - rough) * (1.0 - rough) * 1.6;
	vec3 day = open * (city_fall.rgb * (0.72 + 0.28 * n.y) + city_sun.rgb * open * (0.25 + max(dot(n, city_sun_way.xyz), 0.0)));
	return light * mix(0.34, k * 1.25, one) + core + day;
}
