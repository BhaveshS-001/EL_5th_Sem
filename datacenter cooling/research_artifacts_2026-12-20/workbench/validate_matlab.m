a=dlmread('out/benchmark.csv',',',1,0);
j=40*ones(1,16); b=35; x=30; worst=0;
for i=1:size(a,1)
    worst=max(worst,max(abs([j,b,x]-a(i,[11:26,3,4]))));
    q=a(i,10)*(j-b)/16;
    h=a(i,5)*2150*(b-x);
    j=j+(a(i,27:42)-q)/1125;
    x=x+(h-6500*(x-a(i,9)))/85000;
    b=b+(sum(q)-h-14.3*(b-a(i,9)))/(810*.65*2150);
end
assert(worst<1e-8)
if exist('OCTAVE_VERSION','builtin')
    dest='out/Octave_validation.csv';
else
    dest='out/MATLAB_validation.csv';
end
fid=fopen(dest,'w');
fprintf(fid,'max_error_C\n%.16e\n',worst);
fclose(fid);
