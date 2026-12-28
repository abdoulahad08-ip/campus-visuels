# Enquête silencieuse 28/12/2026 - BOA Burkina Faso (BOABF), états financiers 2025 (brvm.org) + classeur v8
pnb=(57_489_834_311,57_819_599_384); rbe=(30_000_143_863,30_536_861_597)
cdr=(4_302_883_480,8_355_052_420); rex=(25_697_260_383,22_181_809_177)
rn=(22_419_223_685,19_252_015_161); cred=(587_385_207_702,474_063_826_349)
ran=(10_074_844_931,7_122_800_590); dep=(813_312_765_906,877_821_961_416)
rn2023=29.06e9; div_net=397.25; irvm=0.125; n=44_000_000
p=lambda a,b:(b/a-1)*100
print("PNB %+.1f%%"%p(*pnb)); print("RBE %+.1f%%"%p(*rbe))
print("Cout du risque x%.2f (%.2f -> %.2f Md)"%(cdr[1]/cdr[0],cdr[0]/1e9,cdr[1]/1e9))
print("Ecart cout du risque %.2f Md"%((cdr[1]-cdr[0])/1e9))
print("Res expl %+.1f%%"%p(*rex)); print("RN %+.1f%% ; vs 2023 %+.1f%%"%(p(*rn),p(rn2023,rn[1])))
print("Creances clientele %+.1f%%"%p(*cred)); print("Depots %+.1f%%"%p(*dep))
brut=div_net/(1-irvm); print("Div brut %.2f ; total %.3f Md ; > RN de %.2f Md"%(brut,brut*n/1e9,(brut*n-rn[1])/1e9))
print("Report a nouveau %.2f -> %.2f Md (%.2f)"%(ran[0]/1e9,ran[1]/1e9,(ran[1]-ran[0])/1e9))
print("Part du RBE mangee par le risque 2024 %.1f%% 2025 %.1f%%"%(cdr[0]/rbe[0]*100,cdr[1]/rbe[1]*100))
s1=(8.225,10.770); print("RN S1 2026 %+.1f%% ; PNB S1 %+.1f%%"%(p(*s1),p(29.062,27.539)))
