a=csvRead("out/benchmark.csv",",",".","double",[],[],[],1);
j=40*ones(1,16); b=35; x=30; worst=0;
for i=1:size(a,1)
    worst=max(worst,max(abs([j,b,x]-a(i,[11:26,3,4]))));
    q=a(i,10)*(j-b)/16;
    h=a(i,5)*2150*(b-x);
    j=j+(a(i,27:42)-q)/1125;
    x=x+(h-6500*(x-a(i,9)))/85000;
    b=b+(sum(q)-h-14.3*(b-a(i,9)))/(810*.65*2150);
end
if worst>=1e-8 | isnan(worst) then error("Replay failed"); end
csvWrite(["max_error_C";msprintf("%.16e",worst)],"out/Scilab_validation.csv");
exit
