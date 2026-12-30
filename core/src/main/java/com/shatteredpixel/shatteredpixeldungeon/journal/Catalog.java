/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.journal;

import com.shatteredpixel.shatteredpixeldungeon.Badges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.Amulet;
import com.shatteredpixel.shatteredpixeldungeon.items.Ankh;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneResin;
import com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal;
import com.shatteredpixel.shatteredpixeldungeon.items.Dewdrop;
import com.shatteredpixel.shatteredpixeldungeon.items.DimensionTicket;
import com.shatteredpixel.shatteredpixeldungeon.items.EnergyCrystal;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.Honeypot;
import com.shatteredpixel.shatteredpixeldungeon.items.KingsCrown;
import com.shatteredpixel.shatteredpixeldungeon.items.LiquidMetal;
import com.shatteredpixel.shatteredpixeldungeon.items.Stylus;
import com.shatteredpixel.shatteredpixeldungeon.items.TengusMask;
import com.shatteredpixel.shatteredpixeldungeon.items.Torch;
import com.shatteredpixel.shatteredpixeldungeon.items.Waterskin;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.MagicalHolster;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.PotionBandolier;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.ScrollHolder;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.VelvetPouch;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.ArcaneBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.Bomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.Firebomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.FlashBangBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.FrostBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.HolyBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.Noisemaker;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.RegrowthBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.ShrapnelBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.SmokeBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.WoollyBomb;
import com.shatteredpixel.shatteredpixeldungeon.items.food.BananaMilk;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Berry;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.FriedChicken;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.SpicyChicken;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.SoyChicken;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Dakgangjeong;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.PickledRadish;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Apple;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Banana;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Strawberry;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Grapes;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Watermelon;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Tangerine;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Peach;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Lollipop;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.CottonCandy;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.GummyBears;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.StarCandy;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Dalgona;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.MintCandy;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Hamburger;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.DoubleCheeseburger;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.FrenchFries;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.OnionRings;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.ChickenNuggets;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Milkshake;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.ArmyStewKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.GambasKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.CreamPastaKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.MalatangKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.SteakKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Crowbar;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ClawHammer;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Hoodie;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.PaddedJacket;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.LeatherJacket;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Tracksuit;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.TrenchCoat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Bungeoppang;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Butter;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Blandfruit;
import com.shatteredpixel.shatteredpixeldungeon.items.food.ChargrilledMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.CupCoffee;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.items.food.FrozenCarpaccio;
import com.shatteredpixel.shatteredpixeldungeon.items.food.MeatPie;
import com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Pasty;
import com.shatteredpixel.shatteredpixeldungeon.items.food.PhantomMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Pudding;
import com.shatteredpixel.shatteredpixeldungeon.items.food.SmallRation;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StewedMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StrawberryCake;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StrawberryMilk;
import com.shatteredpixel.shatteredpixeldungeon.items.food.SupplyRation;
import com.shatteredpixel.shatteredpixeldungeon.items.keys.CrystalKey;
import com.shatteredpixel.shatteredpixeldungeon.items.keys.GoldenKey;
import com.shatteredpixel.shatteredpixeldungeon.items.keys.IronKey;
import com.shatteredpixel.shatteredpixeldungeon.items.keys.WornKey;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.AquaBrew;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.BlizzardBrew;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.CausticBrew;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.InfernalBrew;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.ShockingBrew;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.brews.UnstableBrew;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfAquaticRejuvenation;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfArcaneArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfDragonsBlood;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfFeatherFall;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfHoneyedHealing;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfIcyTouch;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfMight;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.elixirs.ElixirOfToxicEssence;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.exotic.ExoticPotion;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.CeremonialCandle;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.CorpseDust;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.DarkGold;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.DwarfToken;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.Embers;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.EscapeCrystal;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.GooBlob;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.ImpStatue;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.MetalShard;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.VaultBeacon;
import com.shatteredpixel.shatteredpixeldungeon.items.remains.BowFragment;
import com.shatteredpixel.shatteredpixeldungeon.items.remains.BrokenHilt;
import com.shatteredpixel.shatteredpixeldungeon.items.remains.BrokenStaff;
import com.shatteredpixel.shatteredpixeldungeon.items.remains.CloakScrap;
import com.shatteredpixel.shatteredpixeldungeon.items.remains.SealShard;
import com.shatteredpixel.shatteredpixeldungeon.items.remains.TornPage;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ExoticScroll;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.Alchemize;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.BeaconOfReturning;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.CurseInfusion;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.MagicalInfusion;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.PhaseShift;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.ReclaimTrap;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.Recycle;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.SummonElemental;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.TelekineticGrab;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.UnstableSpell;
import com.shatteredpixel.shatteredpixeldungeon.items.spells.WildEnergy;
import com.shatteredpixel.shatteredpixeldungeon.items.trinkets.TrinketCatalyst;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.TippedDart;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.utils.Bundle;

import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashMap;

//For items, but includes a few item-like effects, such as enchantments
public enum Catalog {

	//EQUIPMENT
	MELEE_WEAPONS,
	ARMOR,
	ENCHANTMENTS,
	GLYPHS,
	THROWN_WEAPONS,
	WANDS,
	RINGS,
	ARTIFACTS,
	TRINKETS,
	MISC_EQUIPMENT,

	//CONSUMABLES
	POTIONS,
	SEEDS,
	SCROLLS,
	STONES,
	FOOD,
	EXOTIC_POTIONS,
	EXOTIC_SCROLLS,
	BOMBS,
	TIPPED_DARTS,
	BREWS_ELIXIRS,
	SPELLS,
	MISC_CONSUMABLES,

	//모드: 운명의 딜러(도박사) 뽑기에서만 나오는 장비 — 도감의 전용 목록
	GACHA_FOUR,
	GACHA_FIVE,
	GACHA_FOOD,
	GACHA_SIX;

	//tracks whether an item has been collected while identified
	private final LinkedHashMap<Class<?>, Boolean> seen = new LinkedHashMap<>();
	//tracks upgrades spent for equipment, uses for consumables
	private final LinkedHashMap<Class<?>, Integer> useCount = new LinkedHashMap<>();
	
	public Collection<Class<?>> items(){
		return seen.keySet();
	}

	//should only be used when initializing
	private void addItems( Class<?>... items){
		for (Class<?> item : items){
			seen.put(item, false);
			useCount.put(item, 0);
		}
	}

	public String title(){
		return Messages.get(this, name() + ".title");
	}

	public int totalItems(){
		return seen.size();
	}

	public int totalSeen(){
		int seenTotal = 0;
		for (boolean itemSeen : seen.values()){
			if (itemSeen) seenTotal++;
		}
		return seenTotal;
	}

	static {

		MELEE_WEAPONS.addItems(Generator.Category.WEP_T1.classes);
		MELEE_WEAPONS.addItems(Generator.Category.WEP_T2.classes);
		MELEE_WEAPONS.addItems(Crowbar.class, ClawHammer.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Excalibur.class); //차원 균열 단검은 5티어 목록(WEP_T5)으로 들어감
		MELEE_WEAPONS.addItems(Generator.Category.WEP_T3.classes);
		MELEE_WEAPONS.addItems(Generator.Category.WEP_T4.classes);
		MELEE_WEAPONS.addItems(Generator.Category.WEP_T5.classes);
		//합성 장비 (연금술 솥, items/Synthesis)
		MELEE_WEAPONS.addItems(com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AncientRuneSword.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HauntedKatana.class,
				com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DragonSlayer.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.GreatDragonBlade.class,
				com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.FlickerBlade.class);
		MELEE_WEAPONS.addItems(com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedLongsword.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedBattleAxe.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedFlail.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedRunicBlade.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedAssassinsBlade.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedCrossbow.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedKatana.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedCrescentBlade.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedPyeongon.class);

		ARMOR.addItems(Generator.Category.ARMOR.classes);
		ARMOR.addItems(com.shatteredpixel.shatteredpixeldungeon.items.armor.ErodedScaleArmor.class);   //합성
		ARMOR.addItems(Hoodie.class, PaddedJacket.class, LeatherJacket.class, Tracksuit.class, TrenchCoat.class);

		THROWN_WEAPONS.addItems(Generator.Category.MIS_T1.classes);
		THROWN_WEAPONS.addItems(Generator.Category.MIS_T2.classes);
		THROWN_WEAPONS.addItems(Generator.Category.MIS_T3.classes);
		THROWN_WEAPONS.addItems(Generator.Category.MIS_T4.classes);
		THROWN_WEAPONS.addItems(Generator.Category.MIS_T5.classes);

		ENCHANTMENTS.addItems(Weapon.Enchantment.common);
		ENCHANTMENTS.addItems(Weapon.Enchantment.uncommon);
		ENCHANTMENTS.addItems(Weapon.Enchantment.rare);
		ENCHANTMENTS.addItems(Weapon.Enchantment.curses);

		GLYPHS.addItems(Armor.Glyph.common);
		GLYPHS.addItems(Armor.Glyph.uncommon);
		GLYPHS.addItems(Armor.Glyph.rare);
		GLYPHS.addItems(Armor.Glyph.curses);

		WANDS.addItems(Generator.Category.WAND.classes);
		WANDS.addItems(com.shatteredpixel.shatteredpixeldungeon.items.wands.DragonBreathStaff.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfPrism.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfDestruction.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLightAndDark.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfEarthCore.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfWorldTree.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfAbyss.class,
				com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfOvercharge.class, com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfThundercloud.class);   //합성

		RINGS.addItems(Generator.Category.RING.classes);
		RINGS.addItems(com.shatteredpixel.shatteredpixeldungeon.items.rings.MossyRing.class);   //모드: 황무지 도전의 정원 방

		ARTIFACTS.addItems(Generator.Category.ARTIFACT.classes);
		ARTIFACTS.addItems(com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DemonContract.class);   //모드: 뒤집힌 던전 전용
		ARTIFACTS.addItems(com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LiquidGold.class);     //모드: 유물수집가 전용

		TRINKETS.addItems(Generator.Category.TRINKET.classes);

		MISC_EQUIPMENT.addItems(BrokenSeal.class, com.shatteredpixel.shatteredpixeldungeon.items.CompleteSeal.class, com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome.class, SpiritBow.class, Waterskin.class, VelvetPouch.class, com.shatteredpixel.shatteredpixeldungeon.items.bags.FoodBag.class, com.shatteredpixel.shatteredpixeldungeon.items.bags.GearCase.class,
				PotionBandolier.class, ScrollHolder.class, MagicalHolster.class, Amulet.class,
				com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AdventureRecord.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.JourneySteps.class);



		POTIONS.addItems(Generator.Category.POTION.classes);

		SCROLLS.addItems(Generator.Category.SCROLL.classes);

		SEEDS.addItems(Generator.Category.SEED.classes);

		STONES.addItems(Generator.Category.STONE.classes);

		FOOD.addItems( Food.class, Pasty.class, MysteryMeat.class, ChargrilledMeat.class,
				StewedMeat.class, FrozenCarpaccio.class, SmallRation.class, Berry.class,
				SupplyRation.class, Blandfruit.class, PhantomMeat.class, MeatPie.class,
				StrawberryMilk.class, CupCoffee.class, EnergyDrink.class, StrawberryCake.class,
				Bungeoppang.class, Pudding.class, BananaMilk.class, Butter.class,
				TriangleKimbap.class, CupRamen.class, ChocoBar.class, BottledWater.class, IonDrink.class,
				CafeLatte.class, Croissant.class, Macaron.class, BubbleTea.class, Parfait.class, BarleyTea.class, Cider.class, Cola.class, CanCoffee.class, Sikhye.class, GrapeJuice.class,
				HotBar.class, PotatoChips.class, Dosirak.class, IcedAmericano.class, Waffle.class,
				Tteokbokki.class, Sundae.class, Odeng.class, Gyeranppang.class, Hotteok.class, Dakkochi.class, Sotteok.class, SweetPotato.class, Chestnuts.class,
				Popcorn.class, Nachos.class, HotDog.class,
				FriedChicken.class, SpicyChicken.class, SoyChicken.class, Dakgangjeong.class, PickledRadish.class, Apple.class,
				Banana.class, Strawberry.class, Grapes.class, Watermelon.class, Tangerine.class, Peach.class,
				Lollipop.class, CottonCandy.class, GummyBears.class, StarCandy.class, Dalgona.class, MintCandy.class,
				Hamburger.class, DoubleCheeseburger.class, FrenchFries.class, OnionRings.class, ChickenNuggets.class, Milkshake.class,
				ArmyStewKit.class, GambasKit.class, CreamPastaKit.class, MalatangKit.class, SteakKit.class,
				ModernFoods.Gimbap.class, ModernFoods.EggSandwich.class, ModernFoods.SteamedBun.class, ModernFoods.BakedEggs.class, ModernFoods.IceBar.class,
				ModernFoods.MatchaLatte.class, ModernFoods.Lemonade.class, ModernFoods.Cheesecake.class, ModernFoods.Scone.class, ModernFoods.Tiramisu.class,
				ModernFoods.FriedDumplings.class, ModernFoods.SeaweedRolls.class, ModernFoods.SquidFritters.class, ModernFoods.Rabokki.class, ModernFoods.MiniGimbap.class,
				ModernFoods.CustardFishbread.class, ModernFoods.WalnutCakes.class, ModernFoods.FlowerBread.class, ModernFoods.PeanutBread.class, ModernFoods.SeedHotteok.class,
				ModernFoods.RicecakeSkewer.class, ModernFoods.LambSkewer.class, ModernFoods.BaconTomatoSkewer.class, ModernFoods.ShrimpSkewer.class, ModernFoods.PorkSkewer.class,
				ModernFoods.GrilledCorn.class, ModernFoods.ButterPotatoes.class, ModernFoods.GrilledRicecake.class, ModernFoods.GrilledFilefish.class, ModernFoods.GinkgoSkewer.class,
				ModernFoods.CaramelPopcorn.class, ModernFoods.ButterSquid.class, ModernFoods.Churros.class, ModernFoods.Pretzel.class, ModernFoods.Slush.class,
				ModernFoods.ScallionChicken.class, ModernFoods.GarlicChicken.class, ModernFoods.CheeseChicken.class, ModernFoods.CheeseBalls.class, ModernFoods.Coleslaw.class,
				ModernFoods.Kiwi.class, ModernFoods.Pineapple.class, ModernFoods.Mango.class, ModernFoods.Blueberries.class, ModernFoods.Cherries.class,
				ModernFoods.Tanghulu.class, ModernFoods.Marshmallows.class, ModernFoods.JellyBeans.class, ModernFoods.Caramels.class, ModernFoods.Truffles.class,
				ModernFoods.ShrimpBurger.class, ModernFoods.ChickenBurger.class, ModernFoods.CheeseSticks.class, ModernFoods.ApplePie.class, ModernFoods.SoftCone.class,
				ModernFoods.NabeKit.class, ModernFoods.BibimbapKit.class, ModernFoods.SundubuKit.class, ModernFoods.PajeonKit.class, ModernFoods.GalbiKit.class,
				ModernFoods.TunaTriangle.class, ModernFoods.BibimTriangle.class, ModernFoods.CutletBox.class, ModernFoods.PorkCupRice.class, ModernFoods.CannedHam.class,
				ModernFoods.JjajangCup.class, ModernFoods.UdonCup.class, ModernFoods.FireNoodles.class, ModernFoods.RiceNoodleCup.class, ModernFoods.CupTteokbokki.class,
				ModernFoods.FriedDrumstick.class, ModernFoods.GrilledSausage.class, ModernFoods.CheeseCorndog.class, ModernFoods.SmokedChicken.class, ModernFoods.MeatBun.class,
				ModernFoods.FishcakeCup.class, ModernFoods.HamSandwich.class, ModernFoods.StoreBurger.class, ModernFoods.RedBeanBread.class, ModernFoods.CreamBread.class,
				ModernFoods.SoboroBread.class, ModernFoods.PizzaBread.class, ModernFoods.Castella.class, ModernFoods.ShrimpChips.class, ModernFoods.ConeChips.class,
				ModernFoods.TwistChips.class, ModernFoods.ChocoSticks.class, ModernFoods.ChocoPie.class, ModernFoods.MixedNuts.class, ModernFoods.BeefJerky.class,
				ModernFoods.ChewingGum.class, ModernFoods.GrapeJelly.class, ModernFoods.IceSandwich.class, ModernFoods.NutCone.class, ModernFoods.TubeIce.class,
				ModernFoods.ChocoIceBar.class, ModernFoods.BingsuCup.class, ModernFoods.ChocoMilk.class, ModernFoods.SoyMilk.class, ModernFoods.YogurtDrink.class,
				ModernFoods.StringCheese.class, ModernFoods.VitaminDrink.class, ModernFoods.OrangeJuice.class, ModernFoods.MilkTea.class, ModernFoods.HangoverTonic.class );

		EXOTIC_POTIONS.addItems(ExoticPotion.exoToReg.keySet().toArray(new Class[0]));

		EXOTIC_SCROLLS.addItems(ExoticScroll.exoToReg.keySet().toArray(new Class[0]));

		BOMBS.addItems( Bomb.class, FrostBomb.class, Firebomb.class, SmokeBomb.class, RegrowthBomb.class,
				WoollyBomb.class, Noisemaker.class, FlashBangBomb.class, HolyBomb.class, ArcaneBomb.class, ShrapnelBomb.class);

		TIPPED_DARTS.addItems(TippedDart.types.values().toArray(new Class[0]));

		BREWS_ELIXIRS.addItems( UnstableBrew.class, InfernalBrew.class, BlizzardBrew.class,
				ShockingBrew.class, CausticBrew.class, AquaBrew.class, ElixirOfHoneyedHealing.class,
				ElixirOfAquaticRejuvenation.class, ElixirOfArcaneArmor.class, ElixirOfDragonsBlood.class,
				ElixirOfIcyTouch.class, ElixirOfToxicEssence.class, ElixirOfMight.class, ElixirOfFeatherFall.class,
				com.shatteredpixel.shatteredpixeldungeon.items.potions.ManaPotion.class);

		SPELLS.addItems( UnstableSpell.class, WildEnergy.class, TelekineticGrab.class, PhaseShift.class,
				Alchemize.class, CurseInfusion.class, MagicalInfusion.class, Recycle.class,
				ReclaimTrap.class, SummonElemental.class, BeaconOfReturning.class);

		MISC_CONSUMABLES.addItems( Gold.class, EnergyCrystal.class, Dewdrop.class,
				IronKey.class, GoldenKey.class, CrystalKey.class, WornKey.class,
				TrinketCatalyst.class, Stylus.class, Torch.class, Honeypot.class, Ankh.class,
				CorpseDust.class, Embers.class, CeremonialCandle.class, DarkGold.class, EscapeCrystal.class, VaultBeacon.class, DwarfToken.class, ImpStatue.class,
				GooBlob.class, TengusMask.class, com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire.class, MetalShard.class, com.shatteredpixel.shatteredpixeldungeon.items.quest.GolemHeart.class, KingsCrown.class, com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn.class,
				com.shatteredpixel.shatteredpixeldungeon.items.quest.AbyssRoot.class, com.shatteredpixel.shatteredpixeldungeon.items.quest.LightDarkShard.class, com.shatteredpixel.shatteredpixeldungeon.items.quest.EarthCore.class,
				com.shatteredpixel.shatteredpixeldungeon.items.quest.ChargedSpellbook.class, com.shatteredpixel.shatteredpixeldungeon.items.quest.LibrarianTrace.class, com.shatteredpixel.shatteredpixeldungeon.items.Bookmark.class,
				LiquidMetal.class, ArcaneResin.class,
				SealShard.class, BrokenStaff.class, CloakScrap.class, BowFragment.class, BrokenHilt.class, TornPage.class,
				DimensionTicket.class,
				Bandage.class, Painkiller.class, Antidote.class, PainPatch.class, EyeDrops.class,
				CityMap.class, Encyclopedia.class, Workbook.class, ComicBook.class,
				Flashlight.class, DuctTape.class, FireExtinguisher.class, Whistle.class, ModernCoin.class,
				BurnOintment.class, MotionPill.class, SurvivalGuide.class, Crossword.class, HandWarmer.class,
				StoreGoods.WetTissue.class, StoreGoods.DustMask.class, StoreGoods.Battery.class, StoreGoods.Lighter.class,
				StoreGoods.VinylUmbrella.class, StoreGoods.DisposableCamera.class, StoreGoods.ScratchTicket.class,
				MovieTicket.class);

	}

	public static ArrayList<Catalog> equipmentCatalogs = new ArrayList<>();
	static {
		equipmentCatalogs.add(MELEE_WEAPONS);
		equipmentCatalogs.add(ARMOR);
		equipmentCatalogs.add(ENCHANTMENTS);
		equipmentCatalogs.add(GLYPHS);
		equipmentCatalogs.add(THROWN_WEAPONS);
		equipmentCatalogs.add(WANDS);
		equipmentCatalogs.add(RINGS);
		equipmentCatalogs.add(ARTIFACTS);
		equipmentCatalogs.add(TRINKETS);
		equipmentCatalogs.add(MISC_EQUIPMENT);
	}

	//모드: 뽑기 전용 목록 (도감의 다섯 번째 쪽)
	public static ArrayList<Catalog> gachaCatalogs = new ArrayList<>();
	static {
		GACHA_FOUR.addItems( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.FOUR_GEAR );
		GACHA_FOUR.addItems( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.MASTER_FOUR );
		GACHA_FIVE.addItems( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.FIVE_GEAR );
		gachaCatalogs.add( GACHA_FOUR );
		gachaCatalogs.add( GACHA_FIVE );
		GACHA_FOOD.addItems( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.CASINO_FOODS );
		gachaCatalogs.add( GACHA_FOOD );
		GACHA_SIX.addItems( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.LEGENDS );
		gachaCatalogs.add( GACHA_SIX );
	}

	public static ArrayList<Catalog> consumableCatalogs = new ArrayList<>();
	static {
		consumableCatalogs.add(POTIONS);
		consumableCatalogs.add(SCROLLS);
		consumableCatalogs.add(SEEDS);
		consumableCatalogs.add(STONES);
		consumableCatalogs.add(FOOD);
		consumableCatalogs.add(EXOTIC_POTIONS);
		consumableCatalogs.add(EXOTIC_SCROLLS);
		consumableCatalogs.add(BOMBS);
		consumableCatalogs.add(TIPPED_DARTS);
		consumableCatalogs.add(BREWS_ELIXIRS);
		consumableCatalogs.add(SPELLS);
		consumableCatalogs.add(MISC_CONSUMABLES);
	}
	
	public static boolean isSeen(Class<?> cls){
		for (Catalog cat : values()) {
			if (cat.seen.containsKey(cls)) {
				return cat.seen.get(cls);
			}
		}
		return false;
	}
	
	public static void setSeen(Class<?> cls){
		if (Dungeon.experiment) return; //모드: 실험 모드는 도감에 영향 없음
		for (Catalog cat : values()) {
			if (cat.seen.containsKey(cls) && !cat.seen.get(cls)) {
				cat.seen.put(cls, true);
				Journal.saveNeeded = true;
			}
		}
		Badges.validateCatalogBadges();
	}

	public static int useCount(Class<?> cls){
		for (Catalog cat : values()) {
			if (cat.useCount.containsKey(cls)) {
				return cat.useCount.get(cls);
			}
		}
		return 0;
	}

	public static void countUse(Class<?> cls){
		countUses(cls, 1);
	}

	public static void countUses(Class<?> cls, int uses){
		if (Dungeon.experiment) return; //모드: 실험 모드는 도감에 영향 없음
		for (Catalog cat : values()) {
			if (cat.useCount.containsKey(cls) && cat.useCount.get(cls) != Integer.MAX_VALUE) {
				cat.useCount.put(cls, cat.useCount.get(cls)+uses);
				if (cat.useCount.get(cls) < -1_000_000_000){ //to catch cases of overflow
					cat.useCount.put(cls, Integer.MAX_VALUE);
				}
				Journal.saveNeeded = true;
			}
		}
	}

	private static final String CATALOG_CLASSES = "catalog_classes";
	private static final String CATALOG_SEEN    = "catalog_seen";
	private static final String CATALOG_USES    = "catalog_uses";
	
	public static void store( Bundle bundle ){

		ArrayList<Class<?>> classes = new ArrayList<>();
		ArrayList<Boolean> seen = new ArrayList<>();
		ArrayList<Integer> uses = new ArrayList<>();
		
		for (Catalog cat : values()) {
			for (Class<?> item : cat.items()) {
				if (cat.seen.get(item) || cat.useCount.get(item) > 0){
					classes.add(item);
					seen.add(cat.seen.get(item));
					uses.add(cat.useCount.get(item));
				}
			}
		}

		Class<?>[] storeCls = new Class[classes.size()];
		boolean[] storeSeen = new boolean[seen.size()];
		int[] storeUses = new int[uses.size()];

		for (int i = 0; i < storeCls.length; i++){
			storeCls[i] = classes.get(i);
			storeSeen[i] = seen.get(i);
			storeUses[i] = uses.get(i);
		}
		
		bundle.put( CATALOG_CLASSES, storeCls );
		bundle.put( CATALOG_SEEN, storeSeen );
		bundle.put( CATALOG_USES, storeUses );
		
	}
	
	public static void restore( Bundle bundle ){

		if (bundle.contains(CATALOG_CLASSES)){
			Class<?>[] classes = bundle.getClassArray(CATALOG_CLASSES);
			boolean[] seen = bundle.getBooleanArray(CATALOG_SEEN);
			int[] uses = bundle.getIntArray(CATALOG_USES);

			for (int i = 0; i < classes.length; i++){
				for (Catalog cat : values()) {
					if (cat.seen.containsKey(classes[i])) {
						cat.seen.put(classes[i], seen[i]);
						cat.useCount.put(classes[i], uses[i]);
					}
				}

			}
		}

	}

	public static void unload(){
		for (Catalog cat : values()) {
			for (Class cls : cat.seen.keySet()){
				cat.seen.put(cls, false);
				cat.useCount.put(cls, 0);
			}
		}
	}
	
}
