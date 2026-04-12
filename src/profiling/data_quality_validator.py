from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Dict

import great_expectations as gx


BRAZILIAN_UFS = [
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA",
    "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN",
    "RS", "RO", "RR", "SC", "SP", "SE", "TO",
]


class DataQualityValidator:
    """
    Validate raw datasets with Great Expectations and export HTML evidence.
    """

    def __init__(
        self,
        dataset_paths: Dict[str, str],
        project_root: str,
        output_dir: str,
        site_name: str = "local_site",
    ) -> None:
        self.dataset_paths = dataset_paths
        self.project_root = Path(project_root)
        self.output_dir = Path(output_dir)
        self.site_name = site_name

        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _get_context(self):
        """
        Create or reuse a File Data Context under the project root.
        """
        return gx.get_context(mode="file", project_root_dir=str(self.project_root))

    def _ensure_data_docs_site(self, context) -> None:
        """
        Configure a local filesystem Data Docs site.
        """
        site_config = {
            "class_name": "SiteBuilder",
            "site_index_builder": {"class_name": "DefaultSiteIndexBuilder"},
            "store_backend": {
                "class_name": "TupleFilesystemStoreBackend",
                "base_directory": "uncommitted/data_docs/local_site/",
            },
        }

        try:
            context.add_data_docs_site(
                site_name=self.site_name,
                site_config=site_config,
            )
        except Exception:
            try:
                context.update_data_docs_site(
                    site_name=self.site_name,
                    site_config=site_config,
                )
            except Exception:
                # Keep the pipeline resilient if the site already exists
                pass

    def _build_suite(self, dataset_name: str) -> gx.ExpectationSuite:
        """
        Define at least 5 expectations in total, focused on the raw layer.
        """
        suite = gx.ExpectationSuite(name=f"{dataset_name}_raw_suite")

        if dataset_name == "acidentes_dados_abertos":
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="num_acidente")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="data_acidente")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeBetween(
                    column="ano_acidente",
                    min_value=2000,
                    max_value=2100,
                )
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeInSet(
                    column="uf_acidente",
                    value_set=BRAZILIAN_UFS,
                )
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeBetween(
                    column="qtde_obitos",
                    min_value=0,
                )
            )

        elif dataset_name == "localidade":
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="chv_localidade")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="uf")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeInSet(
                    column="uf",
                    value_set=BRAZILIAN_UFS,
                )
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToMatchRegex(
                    column="codigo_ibge",
                    regex=r"^\d+$",
                )
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeBetween(
                    column="qtde_habitantes",
                    min_value=0,
                )
            )

        elif dataset_name == "vitimas":
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="num_acidente")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="tp_envolvido")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="gravidade_lesao")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeBetween(
                    column="qtde_obitos",
                    min_value=0,
                )
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeBetween(
                    column="qtde_feridosilesos",
                    min_value=0,
                )
            )

        elif dataset_name == "tipo_veiculo":
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="num_acidente")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToNotBeNull(column="tipo_veiculo")
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnValuesToBeBetween(
                    column="qtde_veiculos",
                    min_value=0,
                )
            )
            suite.add_expectation(
                gx.expectations.ExpectTableRowCountToBeBetween(min_value=1)
            )
            suite.add_expectation(
                gx.expectations.ExpectColumnToExist(column="ind_veic_estrangeiro")
            )

        else:
            suite.add_expectation(
                gx.expectations.ExpectTableRowCountToBeBetween(min_value=1)
            )

        return suite

    def _read_batch(self, context, file_path: Path):
        """
        Use GX pandas_default datasource to read a local filesystem file.
        """
        suffix = file_path.suffix.lower()

        if suffix == ".csv":
            return context.data_sources.pandas_default.read_csv(str(file_path))

        if suffix == ".parquet":
            return context.data_sources.pandas_default.read_parquet(str(file_path))

        raise ValueError(f"Unsupported file type for GX validation: {file_path}")

    def _export_validation_artifacts(
        self,
        dataset_name: str,
        results,
    ) -> None:
        """
        Export JSON + HTML evidence for the lab.
        """
        summary = results.describe()

        json_output = self.output_dir / f"{dataset_name}_validation_result.json"
        html_output = self.output_dir / f"{dataset_name}_validation_report.html"

        with open(json_output, "w", encoding="utf-8") as file:
            json.dump(summary, file, ensure_ascii=False, indent=4)

        html_content = f"""
        <html>
            <head>
                <meta charset="utf-8">
                <title>GX Validation Report - {dataset_name}</title>
                <style>
                    body {{
                        font-family: Arial, sans-serif;
                        margin: 32px;
                    }}
                    h1 {{
                        margin-bottom: 8px;
                    }}
                    .status {{
                        font-weight: bold;
                        margin-bottom: 16px;
                    }}
                    pre {{
                        background: #f4f4f4;
                        padding: 16px;
                        border-radius: 8px;
                        overflow-x: auto;
                    }}
                </style>
            </head>
            <body>
                <h1>GX Validation Report - {dataset_name}</h1>
                <div class="status">Success: {results.success}</div>
                <pre>{html.escape(json.dumps(summary, ensure_ascii=False, indent=4))}</pre>
            </body>
        </html>
        """

        html_output.write_text(html_content, encoding="utf-8")

    def run(self) -> None:
        context = self._get_context()
        self._ensure_data_docs_site(context)

        for dataset_name, dataset_path in self.dataset_paths.items():
            file_path = Path(dataset_path)

            print(f"Validating dataset with GX: {dataset_name}")
            batch = self._read_batch(context, file_path)
            suite = self._build_suite(dataset_name)
            results = batch.validate(suite)

            self._export_validation_artifacts(dataset_name, results)

            print(
                f"Validation finished for {dataset_name}. Success: {results.success}"
            )

        try:
            context.build_data_docs(site_names=self.site_name)
            print("GX Data Docs were built successfully.")
        except Exception as exc:
            print(f"Data Docs build warning: {exc}")