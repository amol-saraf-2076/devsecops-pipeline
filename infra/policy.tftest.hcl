mock_provider "aws" {}

run "protected_repository" {
  command = plan
  assert {
    condition     = aws_ecr_repository.gate.image_tag_mutability == "IMMUTABLE" && !aws_ecr_repository.gate.force_delete && aws_ecr_repository.gate.image_scanning_configuration[0].scan_on_push
    error_message = "Require immutable tags, image scanning and deletion protection for nonempty repositories."
  }
}
