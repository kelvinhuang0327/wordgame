// Compiled Metal fragment extracted from the installed app's rgbma Shader compressedBlob.
// Generated shader program, not original HLSL/ShaderLab source.
// Source Unity asset SHA-256: 26597fa3d95024b5c34678b6b82285058e95e60c7b5fd739533ddeeea281d916

fragment Mtl_FragmentOut xlatMtlMain(
    constant FGlobals_Type& FGlobals [[ buffer(0) ]],
    sampler sampler_MainTex [[ sampler (0) ]],
    texture2d<half, access::sample > _MainTex [[ texture(0) ]] ,
    Mtl_FragmentIn input [[ stage_in ]])
{
    Mtl_FragmentOut output;
    float4 u_xlat0;
    half4 u_xlat16_0;
    half3 u_xlat16_1;
    float4 u_xlat2;
    half u_xlat16_2;
    float4 u_xlat3;
    half u_xlat16_3;
    float2 u_xlat4;
    float3 u_xlat5;
    half u_xlat16_8;
    float3 u_xlat10;
    float2 u_xlat16;
    half u_xlat16_19;
    u_xlat16_0 = _MainTex.sample(sampler_MainTex, float2(input.TEXCOORD0.xy));
    u_xlat0 = float4(u_xlat16_0) * float4(input.COLOR0);
    u_xlat16_1.xyz = half3(u_xlat0.www * u_xlat0.xyz);
    u_xlat16_19 = FGlobals._Hue * half(0.0174532942);
    u_xlat16_2 = sin(u_xlat16_19);
    u_xlat16_3 = cos(u_xlat16_19);
    u_xlat16_19 = FGlobals._Sat * FGlobals._Val;
    u_xlat16_8 = u_xlat16_3 * u_xlat16_19;
    u_xlat16_19 = u_xlat16_2 * u_xlat16_19;
    u_xlat3 = float4(u_xlat16_8) * float4(0.412999988, 0.300000012, 0.588, 0.885999978);
    u_xlat2 = float4(u_xlat16_8) * float4(0.700999975, 0.587000012, 0.114, 0.298999995);
    u_xlat4.xy = fma(float2(FGlobals._Val), float2(0.298999995, 0.587000012), (-u_xlat3.yz));
    u_xlat16.xy = fma(float2(FGlobals._Val), float2(0.587000012, 0.114), u_xlat3.xw);
    u_xlat4.x = fma(float(u_xlat16_19), 1.25, u_xlat4.x);
    u_xlat10.x = fma((-float(u_xlat16_19)), 1.04999995, u_xlat4.y);
    u_xlat10.x = float(u_xlat16_1.y) * u_xlat10.x;
    u_xlat4.x = fma(u_xlat4.x, float(u_xlat16_1.x), u_xlat10.x);
    u_xlat10.x = fma((-float(u_xlat16_19)), 0.202999994, u_xlat16.y);
    u_xlat16.x = fma(float(u_xlat16_19), 0.0350000001, u_xlat16.x);
    u_xlat0.z = fma(u_xlat10.x, float(u_xlat16_1.z), u_xlat4.x);
    u_xlat4.x = fma(float(FGlobals._Val), 0.298999995, u_xlat2.x);
    u_xlat5.xyz = fma(float3(FGlobals._Val), float3(0.587000012, 0.114, 0.298999995), (-u_xlat2.yzw));
    u_xlat4.x = fma(float(u_xlat16_19), 0.167999998, u_xlat4.x);
    u_xlat10.x = fma(float(u_xlat16_19), 0.330000013, u_xlat5.x);
    u_xlat10.x = float(u_xlat16_1.y) * u_xlat10.x;
    u_xlat4.x = fma(u_xlat4.x, float(u_xlat16_1.x), u_xlat10.x);
    u_xlat10.xz = fma((-float2(u_xlat16_19)), float2(0.497000009, 0.328000009), u_xlat5.yz);
    u_xlat5.x = fma(float(u_xlat16_19), 0.291999996, u_xlat5.y);
    u_xlat0.x = fma(u_xlat10.x, float(u_xlat16_1.z), u_xlat4.x);
    u_xlat4.x = float(u_xlat16_1.x) * u_xlat10.z;
    u_xlat4.x = fma(u_xlat16.x, float(u_xlat16_1.y), u_xlat4.x);
    u_xlat0.y = fma(u_xlat5.x, float(u_xlat16_1.z), u_xlat4.x);
    output.SV_Target0 = half4(u_xlat0);
    return output;
}

