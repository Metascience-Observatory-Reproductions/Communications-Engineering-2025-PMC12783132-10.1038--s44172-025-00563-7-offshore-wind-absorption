% Regenerate the "Annual Wind Power Absorption Rate (%)" column of Supplementary Table 11
% with MATLAB's rng(42); rand, which is the same stream as NumPy's RandomState(42).
% Runs in MATLAB and in GNU Octave (Octave loads the equivalent generator state from
% mt19937_seed42_state.txt). Compares every claimed row with supplementary_table_11.csv.

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed42_state.txt'));
else
  rng(42);
end

first_draws = rand(120, 1);              % stream positions 0-119
rates = 88.65 + 9 * rand(120, 1);        % stream positions 120-239, table rows 1-120
printed = round((rates - 0.0013) * 100) / 100;

% published rates, column 6 of the transcription
fid = fopen('supplementary_table_11.csv', 'r', 'n', 'UTF-8');
fgetl(fid);                               % header
pub = zeros(120, 1);
for k = 1:120
  line = fgetl(fid);
  parts = strsplit(line, ',');
  pub(k) = str2double(parts{end});
end
fclose(fid);

claimed = true(120, 1);
claimed([1, 51, 73]) = false;
ok = nnz(abs(printed - pub) < 1e-9 & claimed);
n = nnz(claimed);
fprintf('%d of %d claimed rates reproduced in MATLAB/Octave.\n', ok, n);
if ok ~= n
  exit(1);
end
