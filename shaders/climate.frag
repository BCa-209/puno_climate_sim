#version 330 core
out vec4 FragColor;

in vec2 TexCoord;
in vec3 Normal;
in vec3 FragPos;

uniform sampler2D tempMap;

void main()
{
    float temp = texture(tempMap, TexCoord).r;
    float normalized = clamp((temp + 5.0) / 25.0, 0.0, 1.0);
    
    vec3 colorCold = vec3(0.0, 0.2, 0.8);
    vec3 colorHot  = vec3(0.9, 0.1, 0.1);
    vec3 tempColor = mix(colorCold, colorHot, normalized);
    
    vec3 lightDir = normalize(vec3(0.5, 1.0, 0.3));
    float diff = max(dot(Normal, lightDir), 0.0);
    
    vec3 ambient = 0.3 * tempColor; 
    vec3 diffuse = diff * tempColor; 
    
    FragColor = vec4(ambient + diffuse, 1.0);
}