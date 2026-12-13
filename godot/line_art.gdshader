shader_type spatial;
render_mode unshaded, cull_disabled, depth_test_disabled, depth_draw_never, fog_disabled;

uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D normal_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;

uniform vec3 paper_color : source_color = vec3(1.0);
uniform vec3 line_color : source_color = vec3(0.0);
uniform float line_width = 1.0;
uniform float depth_threshold = 0.05;
uniform float normal_threshold = 0.5;
uniform float normal_fade_distance = 60.0;

float linear_depth(vec2 uv, mat4 inv_proj) {
	float d = textureLod(depth_tex, uv, 0.0).r;
	if (d <= 0.0) {
		return 1.0e6;
	}
	vec4 v = inv_proj * vec4(uv * 2.0 - 1.0, d, 1.0);
	return -v.z / v.w;
}

vec3 view_normal(vec2 uv) {
	return textureLod(normal_tex, uv, 0.0).xyz * 2.0 - 1.0;
}

void vertex() {
	POSITION = vec4(VERTEX.xy, 1.0, 1.0);
}

void fragment() {
	vec2 px = line_width / VIEWPORT_SIZE;
	vec2 uv = SCREEN_UV;
	float c = linear_depth(uv, INV_PROJECTION_MATRIX);
	vec2 offs[4] = vec2[](vec2(1.0, 0.0), vec2(0.0, 1.0), vec2(1.0, 1.0), vec2(1.0, -1.0));
	float depth_edge = 0.0;
	float normal_edge = 0.0;
	vec3 nc = view_normal(uv);
	for (int i = 0; i < 4; i++) {
		vec2 o = offs[i] * px;
		float a = linear_depth(uv + o, INV_PROJECTION_MATRIX);
		float b = linear_depth(uv - o, INV_PROJECTION_MATRIX);
		float second = abs(a + b - 2.0 * c);
		float ref_depth = min(c, 1.0e5);
		depth_edge = max(depth_edge, second / (depth_threshold * ref_depth));
		vec3 na = view_normal(uv + o);
		vec3 nb = view_normal(uv - o);
		float bend = max(length(na - nc), length(nb - nc));
		normal_edge = max(normal_edge, bend / normal_threshold);
	}
	float fade = 1.0 - smoothstep(normal_fade_distance * 0.5, normal_fade_distance, c);
	float strength = max(smoothstep(0.7, 1.3, depth_edge), smoothstep(0.7, 1.3, normal_edge) * fade);
	if (c >= 1.0e5) {
		strength = 0.0;
	}
	ALBEDO = mix(paper_color, line_color, clamp(strength, 0.0, 1.0));
}
