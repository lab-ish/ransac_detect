# RANSAC Vehicle Detection

> Vehicle detection using RANSAC robust estimation

## Requirements

This software requires packages below:
- numpy
- scipy
- pandas
- matplotlib (for plotting)

## Usage

Copy `config_template.py` to create a configuration file with your modifications.
Run `main.py`` with the created configuration file as an argument to the `-c` option.

```bash
python3 main.py -c conf.py
```

If the option argument is omitted, `config.py` is assumed to be specified.

Once execution is complete, the following files are created in the directory specified by `outdir` in `config.py`:
- A copy of the configuration file (e.g., `20181125_1620_config.py`: copied with a filename containing the date and time)
- Detection results (e.g., `20181125_1620_result.csv`: detection results and several analytical results related to the detection)

If using SAVeD (sequential acoustic vehicle detector), specify it in `config.py`.

### Running with Parameter Variations (Grid Search)

To run the program with parameter variations, generate settings from a file that lists combinations of each parameter, and then execute the shell script repeatedly.

First, edit a copy of `grid_template.py` to list the combinations of each parameter.
List the possible values for each parameter, and define the conditions that the parameter combinations must satisfy in the function `constraints( )`.
Additionally, parameters with names listed in `IGNORE` are excluded from the grid search.
Although the program will run even if you do not specify anything, excluding parameters with long names (such as lists) allows you to generate a parameter combination TSV file with high readability.
Here, we’ll use the code written in `grid.py`.

Next, use `grid_config.py` to generate the configuration files.
By default, the configuration files are created in the `conf/` directory.
The output destination can be changed using the `-c` option.

```bash
python3 grid_config.py -p params.tsv grid.py
```

Note that you can use the `-t` option to check how many parameter combinations there are.
If the `-t` option is specified, the configuration files will not be generated.

```bash
python3 grid_config.py -t grid.py
```
```
96
```

Finally, run `grid_exec.sh` by specifying the parameter information file containing the parameter combinations and the Python program file to be executed.
```bash
./grid_exec.sh main.py conf/params.tsv
```

The parameter information file is copied with a date appended at runtime (e.g., `results/20190130_2230_params.tsv`).

### Analyzing Grid Search Results

Use `grid_summary.py` to analyze grid search results.
By appropriately modifying the function `summarize(result)` to store the desired information from the result file in dictionary format, a DataFrame summarizing each parameter and its results will be generated.

## License

This software is released under the BSD 3-clause license. See ``LICENSE.txt``.

* Copyright (c) 2018-2026, Shigemi ISHIDA
