module "mgmt_network" {
  source = "../modules/network"

  name_prefix        = "secret-society-mgmt"
  vpc_cidr           = var.vpc_cidr
  az                 = var.az
  public_subnet_cidr = var.public_subnet_cidr
  app_subnet_cidr    = var.app_subnet_cidr
}
