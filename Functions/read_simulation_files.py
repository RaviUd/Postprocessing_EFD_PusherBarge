import pandas as pd

#----------------------------------------------- RAO ---------------------------------------------------#
# 1. READ HYDROSTAR FILE
    #  Input:
    #- rao_file_path (str): Path to the .rao file
    #- freq_limit (tuple): Frequency range (min, max)
    #  Output:
    #- df_amplitude: (pd.DataFrame) amplitude DataFrame with frequency column
    #- df_phase: (pd.DataFrame) phase DataFrame with frequency column
def read_hydrostar_rao(rao_file_path, freq_limit=(0, 4)):
    with open(rao_file_path, 'r') as file:
            lines = file.readlines()
    # Find the heading line
    for i, line in enumerate(lines):
        if line.strip().startswith('#HEADING'):
            heading_line_index = i
            break

    # Extract heading angles (assumed same for amplitude and phase)
    headings = list(map(float, lines[heading_line_index].strip().split()[1:]))
    n_headings = len(headings)

    # Initialize storage
    frequencies = []
    amplitudes = []
    phases = []

    # Parse RAO rows
    for line in lines[heading_line_index + 2:]:
        parts = line.strip().split()
        if len(parts) < 1 + 2 * n_headings:
            continue
        freq = float(parts[0])
        if freq_limit[0] <= freq <= freq_limit[1]:
            amp_vals = list(map(float, parts[1:1 + n_headings]))
            phase_vals = list(map(float, parts[1 + n_headings:1 + 2 * n_headings]))
            frequencies.append(freq)
            amplitudes.append(amp_vals)
            phases.append(phase_vals)

    # Create heading labels
    heading_labels = [f'{int(h)}°' for h in headings]

    # Create DataFrames
    df_amplitude = pd.DataFrame(amplitudes, columns=heading_labels)
    df_phase = pd.DataFrame(phases, columns=heading_labels)
    df_amplitude.insert(0, 'Frequency ω (rad/s)', frequencies)
    df_phase.insert(0, 'Frequency ω (rad/s)', frequencies)

    return (
        df_amplitude,
        df_phase
    )
    
#----------------------------------------------- RAO ---------------------------------------------------#
# 1. READ AQWA FILE
    #  Input:
    #- rao_file_path (str): Path to the .csv file
    #- freq_limit (tuple): Frequency range (min, max)
    #  Output:
    #- df_amplitude: (pd.DataFrame) amplitude DataFrame with frequency column
def read_aqwa_rao(rao_file_path, freq_limit=(0, 4)):
    # Handle encoding
    try:
        with open(rao_file_path, 'r', encoding='utf-8-sig') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        with open(rao_file_path, 'r', encoding='ISO-8859-1') as f:
            lines = f.readlines()

    raw_headings = []
    data_start_row = None

    for idx, line in enumerate(lines):
        stripped = line.strip()

        if "*Wave Frequency" in stripped:
            data_start_row = idx
            break

        if '°' in stripped:
            parts = line.split()
            for part in parts:
                if '°' in part:
                    heading_str = part.strip().replace('.0°', '').replace('°', '')
                    try:
                        angle = int(heading_str)
                        if angle == -180:
                            new_angle = 360
                        elif angle < 0:
                            new_angle = 360 + angle
                        else:
                            new_angle = angle
                        raw_headings.append(f"{new_angle}°")
                    except ValueError:
                        raise ValueError(f"Invalid heading format: {part}")
                    break

    if data_start_row is None:
        raise ValueError("Could not find '*Wave Frequency' row.")

    # Read numerical data
    try:
        df_raw = pd.read_csv(rao_file_path, skiprows=data_start_row, encoding='utf-8-sig')
    except UnicodeDecodeError:
        df_raw = pd.read_csv(rao_file_path, skiprows=data_start_row, encoding='ISO-8859-1')

    df_raw.columns = ['Frequency ω (rad/s)'] + raw_headings

    # Apply frequency limit
    freq_min, freq_max = freq_limit
    df_amplitude = df_raw[
        (df_raw['Frequency ω (rad/s)'] >= freq_min) &
        (df_raw['Frequency ω (rad/s)'] <= freq_max)
    ].reset_index(drop=True)

    # Swap '0°' and '360°' if both exist
    columns = list(df_amplitude.columns)
    if '0°' in columns and '360°' in columns:
        idx_0 = columns.index('0°')
        idx_360 = columns.index('360°')
        columns[idx_0], columns[idx_360] = columns[idx_360], columns[idx_0]
        df_amplitude.columns = columns

    # Sort heading columns numerically again after swap
    freq_col = df_amplitude.columns[0]
    heading_cols = sorted(df_amplitude.columns[1:], key=lambda x: int(x.replace('°', '')))
    df_amplitude = df_amplitude[[freq_col] + heading_cols]

    return df_amplitude
