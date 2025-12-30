#version 330 core
in vec2 TexCoord;
out vec4 FragColor;
uniform sampler2D text;
uniform vec3 textColor;
void main() {
    vec4 s = texture(text, TexCoord);
    FragColor = s
}