import logging

class PipelineRunner:
    def __init__(self, steps):
        self.steps = steps
        self.logger = logging.getLogger("pipeline")

    def run(self, input_data, context = None):
        if context is None:
            context = {}
        data = input_data

        for step in self.steps:
            self.logger.info(f"Executing {step.__class__.__name__}")
            data = step.run(data, context)

        self.logger.info(f"Pipeline completed | Context: {context}")
        return data
