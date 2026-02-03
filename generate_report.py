"""
Direct LaTeX Report Generator for Beam Analysis
Generates a professional PDF engineering report with SFD and BMD diagrams
"""

import pandas as pd
import numpy as np
import os
import sys
import subprocess
import argparse


class ContourDiagramGenerator:

    def __init__(self, x_coords, values, min_val=None, max_val=None):
        self.x_orig = np.array(x_coords, dtype=float)
        self.values_orig = np.array(values, dtype=float)

        self.min_val = float(np.min(values)) if min_val is None else float(min_val)
        self.max_val = float(np.max(values)) if max_val is None else float(max_val)

        self.x_interp = None
        self.values_interp = None

    def interpolate(self, points_per_segment=25):

        x_interp = []
        y_interp = []

        for i in range(len(self.x_orig) - 1):
            x0, x1 = self.x_orig[i], self.x_orig[i + 1]
            y0, y1 = self.values_orig[i], self.values_orig[i + 1]

            xs = np.linspace(x0, x1, points_per_segment, endpoint=False)
            ys = np.linspace(y0, y1, points_per_segment, endpoint=False)

            x_interp.extend(xs)
            y_interp.extend(ys)

        x_interp.append(self.x_orig[-1])
        y_interp.append(self.values_orig[-1])

        self.x_interp = np.array(x_interp)
        self.values_interp = np.array(y_interp)

        return self.x_interp, self.values_interp

    @staticmethod
    def map_value_to_color(value, min_val, max_val, colormap_size=1000):
        if max_val == min_val:
            return colormap_size // 2

        normalized = (value - min_val) / (max_val - min_val)
        color_pos = int(normalized * colormap_size)
        return max(0, min(colormap_size, color_pos))

    def generate_tikz_lines(self, zero_level=0.0, line_width=0.8):
 
        if self.x_interp is None or self.values_interp is None:
            raise ValueError("Call interpolate() before generate_tikz_lines().")

        lines = []
        for x, val in zip(self.x_interp, self.values_interp):
            color_pos = self.map_value_to_color(val, self.min_val, self.max_val)
            code = (
                f"\\draw[color of colormap={{{color_pos}}}, "
                f"line width={line_width}pt] "
                f"({x:.4f},{zero_level:.5f}) -- ({x:.4f},{val:.5f});"
            )
            lines.append(code)

        return "\n".join(lines)


def generate_latex_document(
    df, beam_image_path, output_filename,
    sfd_tikz, bmd_tikz,
    sf_min, sf_max, bm_min, bm_max
):
    
    # y‑limits with margin
    sf_range = sf_max - sf_min if sf_max != sf_min else 1.0
    bm_range = bm_max - bm_min if bm_max != bm_min else 1.0

    ymin_sfd = sf_min - 0.1 * sf_range
    ymax_sfd = sf_max + 0.1 * sf_range
    ymin_bmd = bm_min - 0.1 * bm_range
    ymax_bmd = bm_max + 0.1 * bm_range

    # table rows
    table_rows = ""
    for _, row in df.iterrows():
        table_rows += (
            f"        {row['x']:.1f} & "
            f"{row['Shear force']:.0f} & "
            f"{row['Bending Moment']:.2f} \\\\\n"
        )

    xmin = df["x"].min()
    xmax = df["x"].max()

    latex_template = rf"""
\documentclass[12pt,a4paper]{{article}}
\usepackage[margin=1in]{{geometry}}
\usepackage{{graphicx}}
\usepackage{{pgfplots}}
\usepackage{{tikz}}
\usepackage{{float}}
\usepackage{{amsmath}}
\usepackage{{booktabs}}
\usepackage{{caption}}
\usepackage{{hyperref}}
\usepackage{{xcolor}}

\pgfplotsset{{compat=1.18}}
\pgfplotsset{{
    colormap={{jet}}{{
        color(0)=(blue)
        color(25)=(cyan)
        color(50)=(green)
        color(75)=(yellow)
        color(100)=(red)
    }}
}}

\title{{Structural Analysis Report\\Simply Supported Beam Analysis}}
\author{{Generated using Python and LaTeX}}
\date{{\today}}

\begin{{document}}

\begin{{titlepage}}
    \centering
    \vspace*{{2cm}}
    {{\Huge\textbf{{Structural Analysis Report}}}}\\[1cm]
    {{\Large Simply Supported Beam Analysis}}\\[2cm]
    {{\large Shear Force and Bending Moment Diagrams}}\\[3cm]
    {{\normalsize Generated using Python, LaTeX and TikZ}}\\[1cm]
    \vfill
    {{\today}}
\end{{titlepage}}

\tableofcontents
\newpage

\section{{Introduction}}

\subsection{{Beam Description}}
This report presents the structural analysis of a simply supported beam
with diagrams for the shear force and bending moment.

\begin{{figure}}[h!]
    \centering
    \includegraphics[width=0.7\textwidth]{{{beam_image_path}}}
    \caption{{Simply Supported Beam Configuration}}
    \label{{fig:beam_config}}
\end{{figure}}

\subsection{{Data Source}}
The force distribution data, including shear force and bending moment values at various positions along the beam, has been obtained from the provided Excel file. This data is used to generate the Shear Force Diagram (SFD) and Bending Moment Diagram (BMD) for structural analysis.


\section{{Input Data}}

The following table presents the force distribution data along the beam length:

\begin{{center}}
\begin{{tabular}}{{|c|c|c|}}
    \hline
    \textbf{{Position (m)}} & \textbf{{Shear Force (kN)}} & \textbf{{Bending Moment (kN$\cdot$m)}} \\
    \hline
{table_rows}    \hline
\end{{tabular}}
\end{{center}}

\section{{Analysis}}

\subsection{{Shear Force Diagram}}

\begin{{figure}}[H]
\centering
\begin{{tikzpicture}}
\begin{{axis}}[
    width=0.95\textwidth,
    height=0.45\textwidth,
    xlabel={{Position along beam (m)}},
    ylabel={{Shear Force (kN)}},
    grid=both,
    grid style={{line width=0.1pt, draw=gray!30}},
    major grid style={{line width=0.2pt, draw=gray!50}},
    axis lines=left,
    xmin={xmin:.3f}, xmax={xmax:.3f},
    ymin={ymin_sfd:.3f}, ymax={ymax_sfd:.3f},
    colorbar,
    colorbar style={{
        ylabel={{Shear Force (kN)}},
        width=0.8cm,
    }},
    point meta min={sf_min:.5f},
    point meta max={sf_max:.5f},
    colormap name=jet,
    every tick label/.append style={{font=\small}},
]

\draw[black, dashed, thin] ({xmin:.3f},0) -- ({xmax:.3f},0);

{sfd_tikz}

\end{{axis}}
\end{{tikzpicture}}
\caption{{Shear Force Diagram}}
\label{{fig:sfd}}
\end{{figure}}

\subsection{{Bending Moment Diagram}}

\begin{{figure}}[H]
\centering
\begin{{tikzpicture}}
\begin{{axis}}[
    width=0.95\textwidth,
    height=0.45\textwidth,
    xlabel={{Position along beam (m)}},
    ylabel={{Bending Moment (kN$\cdot$m)}},
    grid=both,
    grid style={{line width=0.1pt, draw=gray!30}},
    major grid style={{line width=0.2pt, draw=gray!50}},
    axis lines=left,
    xmin={xmin:.3f}, xmax={xmax:.3f},
    ymin={ymin_bmd:.3f}, ymax={ymax_bmd:.3f},
    colorbar,
    colorbar style={{
        ylabel={{Bending Moment (kN$\cdot$m)}},
        width=0.8cm,
    }},
    point meta min={bm_min:.5f},
    point meta max={bm_max:.5f},
    colormap name=jet,
    every tick label/.append style={{font=\small}},
]

\draw[black, dashed, thin] ({xmin:.3f},0) -- ({xmax:.3f},0);

{bmd_tikz}

\end{{axis}}
\end{{tikzpicture}}
\caption{{Bending Moment Diagram}}
\label{{fig:bmd}}
\end{{figure}}

\end{{document}}
"""

    latex = latex_template
    return latex


def compile_latex(tex_filename, output_filename):
    """
    Compile LaTeX file to PDF using pdflatex
    
    Args:
        tex_filename: Input .tex file
        output_filename: Base name for output (without extension)
    
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        print("First LaTeX pass (generating TOC)...")
        result1 = subprocess.run(
            ['pdflatex', '-interaction=nonstopmode', tex_filename],
            capture_output=True,
            text=True
        )
        
        print("Second LaTeX pass (updating references)...")
        result2 = subprocess.run(
            ['pdflatex', '-interaction=nonstopmode', tex_filename],
            capture_output=True,
            text=True
        )
        
        if result2.returncode == 0:
            print(f"PDF compiled successfully: {output_filename}.pdf")
            return True
        else:
            print(f"LaTeX compilation failed!")
            print("Error output:")
            print(result2.stderr)
            return False
            
    except Exception as e:
        print(f"✗ Error during compilation: {e}")
        return False


def generate_report(excel_path, beam_image_path, output_filename='beam_analysis_report'):
    """
    Main function to generate the complete engineering report
    
    Args:
        excel_path: Path to the Excel file containing force data
        beam_image_path: Path to the beam configuration image
        output_filename: Name of the output PDF file (without extension)
    """
    
    # Read the Excel data
    print("Reading force data from Excel file...")
    df = pd.read_excel(excel_path)

    x_coords = df["x"].values
    sfd_vals = df["Shear force"].values
    bmd_vals = df["Bending Moment"].values

    # SFD generator
    sfd_gen = ContourDiagramGenerator(x_coords, sfd_vals)
    sfd_gen.interpolate(points_per_segment=25)
    sfd_tikz = sfd_gen.generate_tikz_lines(zero_level=0.0)
    sf_min, sf_max = sfd_gen.min_val, sfd_gen.max_val

    # BMD generator
    bmd_gen = ContourDiagramGenerator(x_coords, bmd_vals)
    bmd_gen.interpolate(points_per_segment=25)
    bmd_tikz = bmd_gen.generate_tikz_lines(zero_level=0.0)
    bm_min, bm_max = bmd_gen.min_val, bmd_gen.max_val

    # Generate LaTeX document
    print("Generating LaTeX document...")
    latex_content = generate_latex_document(
        df, beam_image_path, output_filename,
        sfd_tikz, bmd_tikz,
        sf_min, sf_max, bm_min, bm_max
    )
    
    # Write LaTeX file
    tex_filename = f"{output_filename}.tex"
    try:
        with open(tex_filename, 'w') as f:
            f.write(latex_content)
        print(f"LaTeX file created: {tex_filename}")
    except Exception as e:
        print(f"Error writing LaTeX file: {e}")
        return False
    
    # Compile to PDF
    print("Compiling LaTeX to PDF...")
    success = compile_latex(tex_filename, output_filename)
    
    # Clean up auxiliary files
    if success:
        aux_extensions = ['.aux', '.log', '.toc', '.out']
        for ext in aux_extensions:
            aux_file = f"{output_filename}{ext}"
            if os.path.exists(aux_file):
                try:
                    os.remove(aux_file)
                except:
                    pass
    
    return success


def main():
    """Main entry point with command-line argument parsing"""
    parser = argparse.ArgumentParser(
        description='Generate a beam analysis report with SFD and BMD diagrams using LaTeX',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s
  %(prog)s --excel data.xlsx --image beam.png
  %(prog)s --output my_report
        '''
    )
    
    parser.add_argument(
        '--excel', 
        type=str, 
        default='force_table.xlsx',
        help='Path to the Excel file containing force data (default: force_table.xlsx)'
    )
    parser.add_argument(
        '--image', 
        type=str, 
        default='simply_supported_beam.png',
        help='Path to the beam configuration image (default: simply_supported_beam.png)'
    )
    parser.add_argument(
        '--output', 
        type=str, 
        default='beam_analysis_report',
        help='Output PDF filename without extension (default: beam_analysis_report)'
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.excel):
        print(f"✗ Error: Excel file not found: {args.excel}")
        return 1
    
    if not os.path.exists(args.image):
        print(f"✗ Error: Beam image not found: {args.image}")
        return 1
    
    print("=" * 70)
    print("Beam Analysis Report Generator")
    print("=" * 70)
    print(f"Excel file:  {args.excel}")
    print(f"Beam image:  {args.image}")
    print(f"Output file: {args.output}.pdf")
    print("=" * 70)
    
    # Generate the report
    success = generate_report(args.excel, args.image, args.output)
    
    if success:
        print("=" * 70)
        print("Report generation completed successfully!")
        print(f"Output: {args.output}.pdf")
        print("=" * 70)
        return 0
    else:
        print("=" * 70)
        print("Report generation failed. Please check the error messages above.")
        print("=" * 70)
        return 1


if __name__ == '__main__':
    sys.exit(main())
