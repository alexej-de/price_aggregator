import typer
import json
import pathlib
import pandas as pd
from price_aggregator.models import Catalog
from price_aggregator.parser import parse_price_list

app = typer.Typer()


@app.command()
def aggregate(
        data_dir: pathlib.Path = typer.Option(..., "--data-dir", "-d", help="Путь к директории с прайс-листами"),
        config_path: pathlib.Path = typer.Option(..., "--config", "-c",
                                                 help="Путь к файлу конфигурации маппинга колонок"),
        output_path: pathlib.Path = typer.Option("summary_report.csv", "--output", "-o",
                                                 help="Путь для сохранения сводного отчета")
):
    """Сбор, очистка, объединение и анализ ценовых предложений."""
    if not config_path.exists():
        typer.echo(f"Error: Config file {config_path} does not exist.", err=True)
        raise typer.Exit(code=1)

    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    catalog = Catalog()

    for file_path in data_dir.iterdir():
        if file_path.suffix.lower() not in ['.csv', '.xlsx', '.ods']:
            continue

        supplier_id = file_path.stem
        if supplier_id not in config:
            continue

        try:
            offers = parse_price_list(file_path, supplier_id, config[supplier_id])
            for offer in offers:
                # В рамках нормализации: сопоставление по очищенному артикулу
                catalog.add_offer(sku=offer.original_sku, name=offer.original_name, offer=offer)
        except Exception as e:
            typer.echo(f"Error processing {file_path.name}: {e}", err=True)

    min_prices = catalog.get_min_price_selection()
    if not min_prices:
        typer.echo("No data aggregated.")
        raise typer.Exit()

    df_report = pd.DataFrame(min_prices)

    if output_path.suffix.lower() == '.xlsx':
        df_report.to_excel(output_path, index=False, engine='openpyxl')
    else:
        df_report.to_csv(output_path, index=False, encoding='utf-8-sig')

    typer.echo(f"Aggregation complete. Results saved to {output_path}")


if __name__ == "__main__":
    app()
