import pandas as pd
import numpy as np

def generate_sem_data(n_samples=500, seed=42):
    np.random.seed(seed)
    
    # Latent variables
    # Design (IV)
    L_Design = np.random.normal(0, 1, n_samples)
    
    # Emotional Response (Mediator) - H1: Design -> ER (beta = 0.72)
    beta_h1 = 0.72
    error_ER = np.random.normal(0, np.sqrt(max(0.1, 1 - beta_h1**2)), n_samples)
    L_ER = beta_h1 * L_Design + error_ER
    
    # Sense of Place (Mediator) - Extra relationship
    L_SP = 0.4 * L_Design + 0.4 * L_ER + np.random.normal(0, 0.5, n_samples)
    
    # Destination Attractiveness (DV) 
    # H3: Design -> DA (beta = 0.41)
    # H2: ER -> DA (beta = 0.63)
    # Target R2 = 0.61
    beta_h2 = 0.63
    beta_h3 = 0.41
    
    # To get a specific R2, we might need to adjust the signal-to-noise ratio
    # or just let the coefficients be what they are and adjust the error scale.
    # Note: With these betas, raw variance explained is ~0.93. 
    # We will use these as path components but scale them if needed to match R2=0.61.
    L_DA_signal = beta_h3 * L_Design + beta_h2 * L_ER
    signal_var = np.var(L_DA_signal)
    # We want signal_var / (signal_var + error_var) = 0.61
    # error_var = signal_var * (1/0.61 - 1)
    error_var_needed = signal_var * (1/0.61 - 1)
    L_DA = L_DA_signal + np.random.normal(0, np.sqrt(error_var_needed), n_samples)

    # Map latent to items (Likert 1-5)
    def latent_to_likert(latent, items=5, noise_level=0.3):
        data = {}
        for i in range(1, items + 1):
            # Loadings around 0.7 - 0.9
            loading = np.random.uniform(0.7, 0.9)
            noise = np.random.normal(0, noise_level, n_samples)
            raw = loading * latent + noise
            # Scale to 1-5
            scaled = np.interp(raw, (raw.min(), raw.max()), (1, 5))
            data[i] = np.round(scaled).astype(int)
        return data

    design_items = latent_to_likert(L_Design, 5)
    er_items = latent_to_likert(L_ER, 3)
    sp_items = latent_to_likert(L_SP, 3)
    da_items = latent_to_likert(L_DA, 4)

    df = pd.DataFrame()
    for i in range(1, 6): df[f'Q{i}'] = design_items[i]
    for i in range(1, 4): df[f'Q{i+5}'] = er_items[i]
    for i in range(1, 4): df[f'Q{i+8}'] = sp_items[i]
    for i in range(1, 5): df[f'Q{i+11}'] = da_items[i]

    # Rename columns to be more descriptive for SEM if needed, 
    # but the user specified Q1-Q15 in their table.
    return df

if __name__ == "__main__":
    df = generate_sem_data(n_samples=400)
    df.to_csv("memorial_survey_data.csv", index=False)
    print("Dataset 'memorial_survey_data.csv' created with 400 samples.")
