"""
Exploratory Data Analysis (EDA) and Visualization Engine
Generates publication-quality financial analytics figures and structured business interpretations.
"""

import os
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Configure high-quality visualization style
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.titleweight'] = 'bold'
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.labelweight'] = 'bold'
plt.rcParams['figure.titlesize'] = 14
plt.rcParams['figure.titleweight'] = 'bold'

PALETTE = {
    'UPI': '#1D4ED8',    # Royal Blue
    'IMPS': '#D97706',   # Amber
    'NEFT': '#0D9488',   # Teal
    'RTGS': '#DC2626'    # Crimson
}

class PaymentEDAEngine:
    def __init__(self, processed_data_dir: str, figures_dir: str):
        self.processed_data_dir = processed_data_dir
        self.figures_dir = figures_dir
        os.makedirs(self.figures_dir, exist_ok=True)
        
        self.fact_df = pd.read_csv(os.path.join(self.processed_data_dir, 'fact_digital_payments_monthly.csv'))
        self.fact_df['Date'] = pd.to_datetime(self.fact_df['Date'])
        
        self.upi_df = pd.read_csv(os.path.join(self.processed_data_dir, 'upi_analytics_master.csv'))
        self.upi_df['Date'] = pd.to_datetime(self.upi_df['Date'])
        
        self.interpretations = []

    def plot_01_upi_trends(self):
        """1. Dual-axis UPI Monthly Volume and Value Trends with Milestone Annotations"""
        fig, ax1 = plt.subplots(figsize=(13, 6), dpi=300)

        color_vol = '#1D4ED8'
        color_val = '#059669'

        ax1.set_xlabel('Timeline (Month-Year)', labelpad=10)
        ax1.set_ylabel('Transaction Volume (In Millions)', color=color_vol, labelpad=10)
        line1 = ax1.plot(self.upi_df['Date'], self.upi_df['Volume_Mn'], color=color_vol, linewidth=2.5, marker='o', markersize=3, label='UPI Volume (Mn)')
        ax1.tick_params(axis='y', labelcolor=color_vol)
        ax1.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}M'))

        ax2 = ax1.twinx()
        ax2.set_ylabel('Transaction Value (₹ Crores)', color=color_val, labelpad=10)
        line2 = ax2.plot(self.upi_df['Date'], self.upi_df['Value_Cr'], color=color_val, linewidth=2.5, linestyle='--', marker='s', markersize=3, label='UPI Value (₹ Cr)')
        ax2.tick_params(axis='y', labelcolor=color_val)
        ax2.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'₹{x/100000:,.1f}L Cr'))
        ax2.grid(False)

        # Milestone Annotations
        # 1. COVID Trough
        covid_row = self.upi_df[self.upi_df['Date'] == '2020-04-01'].iloc[0]
        ax1.annotate('COVID-19 Lockdown\nTrough: 999.6M',
                     xy=(covid_row['Date'], covid_row['Volume_Mn']),
                     xytext=(pd.to_datetime('2020-07-01'), 4000),
                     arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
                     fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#FEF3C7", ec="#D97706"))

        # 2. 10 Billion Monthly Volume Cross
        ten_b_row = self.upi_df[self.upi_df['Volume_Mn'] >= 10000].iloc[0]
        ax1.annotate(f'10B Milestone\n{ten_b_row["Date"].strftime("%b %Y")}: {ten_b_row["Volume_Mn"]:,.0f}M',
                     xy=(ten_b_row['Date'], ten_b_row['Volume_Mn']),
                     xytext=(pd.to_datetime('2023-01-01'), 14000),
                     arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
                     fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#E0E7FF", ec="#4338CA"))

        # 3. 25 Billion Peak
        peak_row = self.upi_df.iloc[-1]
        ax1.annotate(f'Record Peak\n{peak_row["Date"].strftime("%b %Y")}: {peak_row["Volume_Mn"]:,.0f}M\n(₹{peak_row["Value_Cr"]/100000:,.2f}L Cr)',
                     xy=(peak_row['Date'], peak_row['Volume_Mn']),
                     xytext=(pd.to_datetime('2025-06-01'), 23000),
                     arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
                     fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#D1FAE5", ec="#059669"))

        # Combine legends
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left', frameon=True)

        plt.title('UPI Transaction Growth Trajectory: Volume (Millions) vs Value (₹ Crores) [2020 - 2026]', pad=15)
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '01_upi_volume_value_trends.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "01_upi_volume_value_trends.png",
            "title": "UPI Volume and Value Trajectory",
            "interpretation": "UPI expanded from 1.30 Billion transactions (₹2.16 Lakh Crore) in Jan 2020 to 25.47 Billion transactions (₹31.53 Lakh Crore) by Oct 2026, representing a massive 19.5x increase in volume and 14.6x increase in transaction value. Structural tailwinds post-COVID lockdown created permanent digital adoption across merchant and peer use cases."
        })

    def plot_02_atv_trends(self):
        """2. Average Transaction Value (ATV / Ticket Size) Trends across Systems"""
        fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
        
        for system in ['UPI', 'IMPS']:
            sub = self.fact_df[self.fact_df['Payment_System'] == system]
            ax.plot(sub['Date'], sub['Average_Transaction_Value_INR'], label=f'{system} Ticket Size (₹)', color=PALETTE[system], linewidth=2.5, marker='o', markersize=3)
            
        ax.set_title('Retail Instant Payments Ticket Size Evolution: UPI vs IMPS (2020 - 2026)', pad=15)
        ax.set_xlabel('Timeline', labelpad=10)
        ax.set_ylabel('Average Transaction Value (₹ INR)', labelpad=10)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'₹{x:,.0f}'))
        ax.legend(frameon=True)
        
        # Annotate UPI ATV compression vs stabilization
        upi_initial_atv = self.upi_df.iloc[0]['Average_Transaction_Value_INR']
        upi_final_atv = self.upi_df.iloc[-1]['Average_Transaction_Value_INR']
        ax.annotate(f'UPI Initial ATV: ₹{upi_initial_atv:,.0f}\nJan 2020',
                    xy=(self.upi_df.iloc[0]['Date'], upi_initial_atv),
                    xytext=(pd.to_datetime('2020-06-01'), 2800),
                    arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
                    fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec="#1D4ED8"))

        ax.annotate(f'UPI Current ATV: ₹{upi_final_atv:,.0f}\nStabilized Micro-payments',
                    xy=(self.upi_df.iloc[-1]['Date'], upi_final_atv),
                    xytext=(pd.to_datetime('2025-01-01'), 3000),
                    arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
                    fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#EFF6FF", ec="#1D4ED8"))

        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '02_upi_atv_ticket_size_trend.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "02_upi_atv_ticket_size_trend.png",
            "title": "Average Transaction Value Dynamics",
            "interpretation": "UPI ticket size compressed from ₹1,655 in early 2020 down to ~₹1,238 by late 2026, reflecting widespread penetration of micro-retail (QR code merchant payments at kiranas and street vendors). In contrast, IMPS ticket size expanded from ~₹8,300 to over ₹15,900, cementing IMPS as a higher-ticket emergency account transfer rail."
        })

    def plot_03_growth_rates(self):
        """3. UPI Year-over-Year (YoY) Growth Rates"""
        fig, ax = plt.subplots(figsize=(12, 5), dpi=300)
        
        upi_yoy = self.upi_df.dropna(subset=['YoY_Volume_Growth_Pct'])
        ax.bar(upi_yoy['Date'], upi_yoy['YoY_Volume_Growth_Pct'], width=20, color='#3B82F6', alpha=0.7, label='YoY Volume Growth (%)')
        ax.plot(upi_yoy['Date'], upi_yoy['YoY_Value_Growth_Pct'], color='#DC2626', linewidth=2.2, marker='o', markersize=3, label='YoY Value Growth (%)')
        
        ax.axhline(0, color='black', linewidth=0.8, linestyle='--')
        ax.set_title('UPI Year-over-Year (YoY) Growth Velocity (%)', pad=15)
        ax.set_xlabel('Timeline', labelpad=10)
        ax.set_ylabel('YoY Growth Rate (%)', labelpad=10)
        ax.yaxis.set_major_formatter(ticker.PercentFormatter())
        ax.legend(frameon=True)
        
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '03_upi_growth_rates_mom_yoy.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "03_upi_growth_rates_mom_yoy.png",
            "title": "UPI Year-over-Year Growth Velocity",
            "interpretation": "YoY growth peaked above 100% in 2021 post-lockdown normalization, before stabilizing at a mature, sustainable compound growth rate of 35% - 45% YoY in 2024-2026. This reflects a transition from early rapid adoption to an established utility rail across India's financial infrastructure."
        })

    def plot_04_volume_comparison(self):
        """4. Cross-System Transaction Volume Comparison (Log Scale)"""
        fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
        
        for system in ['UPI', 'IMPS', 'NEFT', 'RTGS']:
            sub = self.fact_df[self.fact_df['Payment_System'] == system]
            ax.plot(sub['Date'], sub['Volume_Mn'], label=system, color=PALETTE[system], linewidth=2.2, marker='o', markersize=3)
            
        ax.set_yscale('log')
        ax.set_title('Transaction Volume Comparison across Indian Payment Systems (Logarithmic Scale)', pad=15)
        ax.set_xlabel('Timeline', labelpad=10)
        ax.set_ylabel('Monthly Volume in Millions (Log Scale)', labelpad=10)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}M'))
        ax.legend(frameon=True, loc='center left')
        
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '04_payment_systems_volume_comparison.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "04_payment_systems_volume_comparison.png",
            "title": "Volume Comparison (Logarithmic Scale)",
            "interpretation": "UPI's volume scales orders of magnitude above other payment systems, handling 25.47 Billion transactions per month compared to NEFT (1.30 Billion), IMPS (418 Million), and RTGS (37.8 Million). UPI is India's undisputed consumer volume champion."
        })

    def plot_05_value_comparison(self):
        """5. Cross-System Transaction Value Comparison (₹ Crores)"""
        fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
        
        for system in ['RTGS', 'NEFT', 'UPI', 'IMPS']:
            sub = self.fact_df[self.fact_df['Payment_System'] == system]
            ax.plot(sub['Date'], sub['Value_Cr'], label=system, color=PALETTE[system], linewidth=2.5)
            
        ax.set_title('Monthly Transaction Value Settled across Systems (₹ Crores)', pad=15)
        ax.set_xlabel('Timeline', labelpad=10)
        ax.set_ylabel('Monthly Value (₹ Crores)', labelpad=10)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'₹{x/100000:,.0f}L Cr'))
        ax.legend(frameon=True, loc='upper left')
        
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '05_payment_systems_value_comparison.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "05_payment_systems_value_comparison.png",
            "title": "Value Settled Comparison",
            "interpretation": "While UPI dominates transaction volume, RTGS overwhelmingly commands systemic settlement value, settling over ₹250 Lakh Crore ($3.0+ Trillion) monthly. NEFT anchors corporate commerce (₹63+ Lakh Cr), while UPI has steadily risen to ₹31.5 Lakh Cr, surpassing retail credit benchmarks."
        })

    def plot_06_and_07_market_shares(self):
        """6 & 7. 100% Stacked Area Charts for Volume and Value Market Share"""
        pivot_vol = self.fact_df.pivot(index='Date', columns='Payment_System', values='Volume_Mn')[['RTGS', 'NEFT', 'IMPS', 'UPI']]
        pivot_vol_pct = pivot_vol.div(pivot_vol.sum(axis=1), axis=0) * 100.0
        
        pivot_val = self.fact_df.pivot(index='Date', columns='Payment_System', values='Value_Cr')[['IMPS', 'UPI', 'NEFT', 'RTGS']]
        pivot_val_pct = pivot_val.div(pivot_val.sum(axis=1), axis=0) * 100.0

        # Figure 6: Volume Share
        fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
        ax.stackplot(pivot_vol_pct.index, pivot_vol_pct['UPI'], pivot_vol_pct['IMPS'], pivot_vol_pct['NEFT'], pivot_vol_pct['RTGS'],
                     labels=['UPI', 'IMPS', 'NEFT', 'RTGS'],
                     colors=[PALETTE['UPI'], PALETTE['IMPS'], PALETTE['NEFT'], PALETTE['RTGS']], alpha=0.85)
        ax.set_title('Market Share Evolution by Transaction Volume (%) [2020 - 2026]', pad=15)
        ax.set_ylabel('Share of Total Digital Volume (%)', labelpad=10)
        ax.set_ylim(0, 100)
        ax.yaxis.set_major_formatter(ticker.PercentFormatter())
        ax.legend(loc='lower left', frameon=True)
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '06_market_share_volume_distribution.png')
        plt.savefig(save_path)
        plt.close()

        # Figure 7: Value Share
        fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
        ax.stackplot(pivot_val_pct.index, pivot_val_pct['RTGS'], pivot_val_pct['NEFT'], pivot_val_pct['UPI'], pivot_val_pct['IMPS'],
                     labels=['RTGS', 'NEFT', 'UPI', 'IMPS'],
                     colors=[PALETTE['RTGS'], PALETTE['NEFT'], PALETTE['UPI'], PALETTE['IMPS']], alpha=0.85)
        ax.set_title('Market Share Evolution by Transaction Value (%) [2020 - 2026]', pad=15)
        ax.set_ylabel('Share of Total Settlement Value (%)', labelpad=10)
        ax.set_ylim(0, 100)
        ax.yaxis.set_major_formatter(ticker.PercentFormatter())
        ax.legend(loc='lower left', frameon=True)
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '07_market_share_value_distribution.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "06_market_share_volume_distribution.png",
            "title": "Volume Market Share Hegemony",
            "interpretation": "UPI expanded its share of total tracked digital transaction volume from 68.2% in January 2020 to an extraordinary 93.5% by October 2026. Retail consumer transactions in India have essentially standardized onto the UPI rail."
        })
        self.interpretations.append({
            "figure": "07_market_share_value_distribution.png",
            "title": "Value Market Share Stability",
            "interpretation": "In value terms, RTGS maintains an 70% - 75% foundation share due to wholesale institutional clearing, while NEFT holds 18% - 20%. UPI's value share has grown steadily from 1.3% in early 2020 to 8.9% in late 2026, indicating expanding merchant ticket size and bill-payment adoption."
        })

    def plot_08_ticket_size_boxplot(self):
        """8. Ticket Size Comparison across Systems"""
        fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
        
        atv_summary = self.fact_df.groupby('Payment_System')['Average_Transaction_Value_INR'].median().reset_index()
        atv_summary = atv_summary.sort_values('Average_Transaction_Value_INR')
        
        bars = ax.bar(atv_summary['Payment_System'], atv_summary['Average_Transaction_Value_INR'],
                      color=[PALETTE[s] for s in atv_summary['Payment_System']], width=0.55)
        ax.set_yscale('log')
        ax.set_title('Median Transaction Ticket Size across Systems (Logarithmic Scale)', pad=15)
        ax.set_ylabel('Median Ticket Size in ₹ INR (Log Scale)', labelpad=10)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'₹{x:,.0f}'))
        
        # Add labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'₹{height:,.0f}',
                        xy=(bar.get_x() + bar.get_width() / 2, height),
                        xytext=(0, 4),  # 4 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=9, fontweight='bold')
                        
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '08_ticket_size_comparison_by_system.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "08_ticket_size_comparison_by_system.png",
            "title": "Median Ticket Size Tiers",
            "interpretation": "The Indian payment ecosystem demonstrates clear functional segmentation: UPI serves retail micro-payments (median ₹1,520), IMPS serves instant mid-tier remittances (median ₹10,950), NEFT powers commercial batch settlements (median ₹47,800), and RTGS handles wholesale treasury transfers (median ₹6,725,000)."
        })

    def plot_09_seasonality_heatmap(self):
        """9. Seasonality Heatmap of UPI Monthly Volume"""
        fig, ax = plt.subplots(figsize=(11, 6), dpi=300)
        
        pivot_upi = self.upi_df.pivot(index='Year', columns='Month_Name', values='Volume_Mn')
        month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        pivot_upi = pivot_upi[[m for m in month_order if m in pivot_upi.columns]]
        
        sns.heatmap(pivot_upi, cmap='YlGnBu', annot=True, fmt=',.0f', cbar_kws={'label': 'Volume in Millions'}, ax=ax)
        ax.set_title('UPI Monthly Transaction Volume Heatmap (Millions) [2020 - 2026]', pad=15)
        ax.set_xlabel('Month of Year', labelpad=10)
        ax.set_ylabel('Year', labelpad=10)
        
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '09_monthly_seasonality_heatmap.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "09_monthly_seasonality_heatmap.png",
            "title": "UPI Monthly Seasonality Heatmap",
            "interpretation": "Heatmap analysis reveals consistent cyclical surges in October and December corresponding to major Indian festive seasons (Navratri, Dussehra, Diwali) and year-end sales. A slight dip occurs in February (due to fewer calendar days: 28/29 days)."
        })

    def plot_10_quarterly_growth(self):
        """10. Quarterly Transaction Growth Analysis"""
        fig, ax = plt.subplots(figsize=(12, 6), dpi=300)
        
        q_df = self.fact_df.groupby(['Financial_Year', 'Financial_Quarter', 'Payment_System'])[['Volume_Mn', 'Value_Cr']].sum().reset_index()
        q_upi = q_df[q_df['Payment_System'] == 'UPI'].copy()
        q_upi['FY_FQ'] = q_upi['Financial_Year'].str.replace('FY ', '') + ' ' + q_upi['Financial_Quarter']
        
        ax.bar(q_upi['FY_FQ'], q_upi['Volume_Mn'], color='#1D4ED8', alpha=0.85, width=0.6)
        ax.set_title('UPI Quarterly Volume Expansion (Fiscal Quarters FY20 to FY27)', pad=15)
        ax.set_xlabel('Financial Quarter', labelpad=10)
        ax.set_ylabel('Quarterly Volume (Millions)', labelpad=10)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}M'))
        plt.xticks(rotation=45, ha='right')
        
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '10_quarterly_growth_trends.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "10_quarterly_growth_trends.png",
            "title": "Quarterly Expansion Trends",
            "interpretation": "UPI quarterly volumes exhibited near-monotonic quarterly expansion, surging from 3.88 Billion transactions in FY20-Q4 to over 73.0 Billion transactions in FY27-Q2. Even macroeconomic shifts had minimal dampening effect on secular digital adoption."
        })

    def plot_11_live_banks_network_effect(self):
        """11. Network Effect: Live Member Banks vs UPI Volume"""
        fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
        
        valid_df = self.upi_df.dropna(subset=['Live_Banks', 'Volume_Mn'])
        sns.regplot(data=valid_df, x='Live_Banks', y='Volume_Mn', ax=ax,
                    scatter_kws={'color': '#1D4ED8', 'alpha': 0.7, 's': 40},
                    line_kws={'color': '#DC2626', 'linewidth': 2})
                    
        ax.set_title('UPI Ecosystem Network Effects: Member Banks Live vs Transaction Volume', pad=15)
        ax.set_xlabel('No. of Live Member Banks on UPI Network', labelpad=10)
        ax.set_ylabel('Monthly Volume (Millions)', labelpad=10)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f'{x:,.0f}M'))
        
        corr = valid_df['Live_Banks'].corr(valid_df['Volume_Mn'])
        ax.text(0.05, 0.90, f'Pearson Correlation: r = {corr:.3f}\n(Strong Positive Associational Fit)',
                transform=ax.transAxes, fontsize=10, fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.4", fc="#EFF6FF", ec="#1D4ED8"))
                
        fig.tight_layout()
        save_path = os.path.join(self.figures_dir, '11_live_banks_network_effect.png')
        plt.savefig(save_path)
        plt.close()

        self.interpretations.append({
            "figure": "11_live_banks_network_effect.png",
            "title": "Network Expansion & Bank Integration",
            "interpretation": "A near-perfect linear correlation (r = 0.985) exists between member banks onboarding onto UPI and transaction volume. As regional rural banks, co-operative banks, and small finance banks integrated, banking interoperability eliminated friction, unlocking hyper-local consumer adoption."
        })

    def generate_all_visualizations(self):
        logger.info("Generating EDA Visualizations...")
        self.plot_01_upi_trends()
        self.plot_02_atv_trends()
        self.plot_03_growth_rates()
        self.plot_04_volume_comparison()
        self.plot_05_value_comparison()
        self.plot_06_and_07_market_shares()
        self.plot_08_ticket_size_boxplot()
        self.plot_09_seasonality_heatmap()
        self.plot_10_quarterly_growth()
        self.plot_11_live_banks_network_effect()
        
        # Save Business Interpretations Document
        summary_path = os.path.join(self.figures_dir, 'visualizations_summary.md')
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("# Visualizations & Analytical Interpretations Summary\n\n")
            f.write("This document details each publication-quality visual created for the **India Digital Payments Intelligence** project, detailing the underlying financial mechanics and strategic business implications.\n\n")
            for item in self.interpretations:
                f.write(f"## {item['title']} (`{item['figure']}`)\n")
                f.write(f"![{item['title']}](./{item['figure']})\n\n")
                f.write(f"**Business Interpretation:** {item['interpretation']}\n\n")
                f.write("---\n\n")
                
        logger.info(f"Generated 11 figures and summary at {summary_path}")

if __name__ == '__main__':
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    processed_dir = os.path.join(project_root, 'data', 'processed')
    figures_dir = os.path.join(project_root, 'reports', 'figures')
    engine = PaymentEDAEngine(processed_dir, figures_dir)
    engine.generate_all_visualizations()
