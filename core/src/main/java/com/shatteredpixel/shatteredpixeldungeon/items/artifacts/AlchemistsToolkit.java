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

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.plants.Rotberry;
import com.shatteredpixel.shatteredpixeldungeon.plants.Plant;
import com.shatteredpixel.shatteredpixeldungeon.levels.traps.Trap;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfEnergy;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.AlchemyScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

public class AlchemistsToolkit extends Artifact {

	{
		image = ItemSpriteSheet.ARTIFACT_TOOLKIT;
		defaultAction = AC_BREW;

		levelCap = 10;
		
		charge = 0;
		partialCharge = 0;
	}

	public static final String AC_BREW = "BREW";
	public static final String AC_ENERGIZE = "ENERGIZE";
	//모드: 유물수집가의 '만물 분해' — 곁의 지형지물을 에너지로 (한 층에 정해진 횟수만)
	public static final String AC_DISMANTLE = "DISMANTLE";
	public static final int DISMANTLE_MAX = 4;
	private int brokenFloor = -1, brokenCount = 0;

	private int dismantleMax(){ return Math.round( DISMANTLE_MAX * CollectorBonus.grace( this ) ); }

	private int dismantlesLeft(){
		int floor = Dungeon.depth * 10 + Dungeon.branch;
		return brokenFloor == floor ? Math.max(0, dismantleMax() - brokenCount) : dismantleMax();
	}

	//그 칸을 분해하면 나오는 에너지 (0 = 분해할 수 없음)
	private static int energyIn( int cell ){
		Level l = Dungeon.level;
		Trap t = l.traps.get(cell);
		if (t != null && t.visible && t.active && t.disarmedByActivation) return 2;
		Plant p = l.plants.get(cell);
		if (p != null) return p instanceof Rotberry ? 0 : 2;
		//층에 따로 그려 넣은 그림이 덮인 칸은 지형만 바꾸면 어긋나 보임
		for (CustomTilemap c : l.customTiles) if (covers(c, cell)) return 0;
		for (CustomTilemap c : l.customWalls) if (covers(c, cell)) return 0;
		switch (l.map[cell]){
			case Terrain.BARRICADE: case Terrain.STATUE: case Terrain.STATUE_SP: return 2;
			case Terrain.BOOKSHELF: return 1;
			default: return 0;
		}
	}

	private static boolean covers( CustomTilemap c, int cell ){
		int x = cell % Dungeon.level.width(), y = cell / Dungeon.level.width();
		return x >= c.tileX && y >= c.tileY && x < c.tileX + c.tileW && y < c.tileY + c.tileH;
	}

	private final CellSelector.Listener breaker = new CellSelector.Listener() {
		@Override
		public void onSelect(Integer cell) {
			if (cell == null) return;
			Hero hero = Dungeon.hero;
			int energy = Dungeon.level.adjacent(hero.pos, cell) && Actor.findChar(cell) == null ? energyIn(cell) : 0;
			if (energy <= 0){
				GLog.w( Messages.get(AlchemistsToolkit.class, "dismantle_target") );
				return;
			}
			Level l = Dungeon.level;
			if (l.traps.get(cell) != null && l.traps.get(cell).active){
				l.traps.get(cell).disarm();
			} else if (l.plants.get(cell) != null){
				l.uproot(cell);
			} else {
				Level.set(cell, l.map[cell] == Terrain.STATUE_SP ? Terrain.EMPTY_SP : Terrain.EMPTY);
			}
			GameScene.updateMap(cell);
			int floor = Dungeon.depth * 10 + Dungeon.branch;
			brokenCount = brokenFloor == floor ? brokenCount + 1 : 1;
			brokenFloor = floor;
			energy = Math.round( energy * CollectorBonus.surge() );
			charge += energy;
			{ Talent.onArtifactUsed(hero); CollectorBonus.onUse(hero, AlchemistsToolkit.class); }
			CellEmitter.get(cell).burst(Speck.factory(Speck.WOOL), 6);
			CellEmitter.center(cell).burst(Speck.factory(Speck.STAR), 4);
			Sample.INSTANCE.play(Assets.Sounds.EVOKE, 0.8f, 1.2f);
			Sample.INSTANCE.play(Assets.Sounds.SHATTER, 0.6f, 0.8f);
			hero.sprite.showStatusWithIcon(0x44CCFF, Integer.toString(energy), FloatingText.ENERGY);
			hero.sprite.operate(cell);
			Dungeon.observe();
			GameScene.updateFog();
			hero.spendAndNext(1f);
			updateQuickslot();
		}

		@Override
		public String prompt() {
			return Messages.get(AlchemistsToolkit.class, "dismantle_prompt", dismantlesLeft());
		}
	};

	private float warmUpDelay;

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		if (isEquipped( hero ) && !cursed && hero.buff(MagicImmune.class) == null) {
			actions.add(AC_BREW);
			if (level() < levelCap) {
				actions.add(AC_ENERGIZE);
			}
		}
		if (CollectorBonus.active(hero, AlchemistsToolkit.class)) {
			actions.add(AC_DISMANTLE);
		}
		return actions;
	}

	@Override
	public void execute(Hero hero, String action ) {

		super.execute(hero, action);

		if (hero.buff(MagicImmune.class) != null) return;

		if (action.equals(AC_BREW)){
			if (!isEquipped(hero))              GLog.i( Messages.get(this, "need_to_equip") );
			else if (cursed)                    GLog.w( Messages.get(this, "cursed") );
			else if (warmUpDelay > 0)           GLog.w( Messages.get(this, "not_ready") );
			else {
				AlchemyScene.assignToolkit(this);
				Game.switchScene(AlchemyScene.class);
			}
			
		} else if (action.equals(AC_DISMANTLE)){
			if (!CollectorBonus.active(hero, AlchemistsToolkit.class)) return;
			if (warmUpDelay > 0)                GLog.w( Messages.get(this, "not_ready") );
			else if (dismantlesLeft() <= 0)     GLog.w( Messages.get(this, "dismantle_spent", dismantleMax()) );
			else                                GameScene.selectCell(breaker);

		} else if (action.equals(AC_ENERGIZE)){
			if (!isEquipped(hero))              GLog.i( Messages.get(this, "need_to_equip") );
			else if (cursed)                    GLog.w( Messages.get(this, "cursed") );
			else if (Dungeon.energy < 6)        GLog.w( Messages.get(this, "need_energy") );
			else {

				final int maxLevels = Math.min(levelCap - level(), Dungeon.energy/6);

				String[] options;
				if (maxLevels > 1){
					options = new String[]{ Messages.get(this, "energize_1"), Messages.get(this, "energize_all", 6*maxLevels, maxLevels)};
				} else {
					options = new String[]{ Messages.get(this, "energize_1")};
				}

				GameScene.show(new WndOptions(new ItemSprite(image),
						Messages.titleCase(name()),
						Messages.get(this, "energize_desc"),
						options){
					@Override
					protected void onSelect(int index) {
						super.onSelect(index);

						if (index == 0){
							Dungeon.energy -= 6;
							Sample.INSTANCE.play(Assets.Sounds.DRINK);
							Sample.INSTANCE.playDelayed(Assets.Sounds.PUFF, 0.5f);
							Dungeon.hero.sprite.operate(Dungeon.hero.pos);
							upgrade();
							Catalog.countUse(AlchemistsToolkit.class);
						} else if (index == 1){
							Dungeon.energy -= 6*maxLevels;
							Sample.INSTANCE.play(Assets.Sounds.DRINK);
							Sample.INSTANCE.playDelayed(Assets.Sounds.PUFF, 0.5f);
							Dungeon.hero.sprite.operate(Dungeon.hero.pos);
							upgrade(maxLevels);
							Catalog.countUses(AlchemistsToolkit.class, maxLevels);
						}

					}

					@Override
					protected boolean hasIcon(int index) {
						return true;
					}

					@Override
					protected Image getIcon(int index) {
						return new ItemSprite(ItemSpriteSheet.ENERGY);
					}
				});
			}
		}

		updateQuickslot();
	}

	@Override
	public String status() {
		if (isEquipped(Dungeon.hero) && warmUpDelay > 0 && !cursed){
			return Messages.format( "%d%%", Math.max(0, 100 - (int)warmUpDelay) );
		} else {
			return super.status();
		}
	}

	@Override
	protected ArtifactBuff passiveBuff() {
		return new kitEnergy();
	}
	
	@Override
	public void charge(Hero target, float amount) {
		if (target.buff(MagicImmune.class) != null) return;
		partialCharge += 0.25f*amount;
		while (partialCharge >= 1){
			partialCharge--;
			charge++;
			updateQuickslot();
		}
	}

	public int availableEnergy(){
		return charge;
	}

	public int consumeEnergy(int amount){
		int result = amount - charge;
		charge = Math.max(0, charge - amount);
		{ Talent.onArtifactUsed(Dungeon.hero); com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus.onUse(Dungeon.hero, AlchemistsToolkit.class); }
		return Math.max(0, result);
	}

	@Override
	public String desc() {
		String result = Messages.get(this, "desc");

		if (isEquipped(Dungeon.hero)) {
			if (cursed)                 result += "\n\n" + Messages.get(this, "desc_cursed");
			else if (warmUpDelay > 0)   result += "\n\n" + Messages.get(this, "desc_warming");
			else                        result += "\n\n" + Messages.get(this, "desc_hint");
		}
		
		return result;
	}
	
	@Override
	public boolean doEquip(Hero hero) {
		if (super.doEquip(hero)){
			warmUpDelay = 101f;
			return true;
		} else {
			return false;
		}
	}
	
	private static final String WARM_UP = "warm_up";
	private static final String BROKEN_FLOOR = "broken_floor";
	private static final String BROKEN_COUNT = "broken_count";
	
	@Override
	public void storeInBundle(Bundle bundle) {
		super.storeInBundle(bundle);
		bundle.put(WARM_UP, warmUpDelay);
		bundle.put(BROKEN_FLOOR, brokenFloor);
		bundle.put(BROKEN_COUNT, brokenCount);
	}
	
	@Override
	public void restoreFromBundle(Bundle bundle) {
		super.restoreFromBundle(bundle);
		warmUpDelay = bundle.getFloat(WARM_UP);
		if (bundle.contains(BROKEN_FLOOR)){
			brokenFloor = bundle.getInt(BROKEN_FLOOR);
			brokenCount = bundle.getInt(BROKEN_COUNT);
		}
	}
	
	public class kitEnergy extends ArtifactBuff {

		@Override
		public boolean act() {

			if (warmUpDelay > 0){
				if (level() == 10){
					warmUpDelay = 0;
				} else if (warmUpDelay == 101){
					warmUpDelay = 100f;
				} else if (!cursed && target.buff(MagicImmune.class) == null) {
					float turnsToWarmUp = (int) Math.pow(10 - level(), 2);
					warmUpDelay -= 100 / turnsToWarmUp;
				}
				updateQuickslot();
			}

			spend(TICK);
			return true;
		}

		public void gainCharge(float levelPortion) {
			if (cursed || target.buff(MagicImmune.class) != null) return;

			//generates 2 energy every hero level, +1 energy per toolkit level
			//to a max of 12 energy per hero level
			//This means that energy absorbed into the kit is recovered in 5 hero levels
			float chargeGain = (2 + level()) * levelPortion;
			chargeGain *= rate( target );
			partialCharge += chargeGain;

			//charge is in increments of 1 energy.
			while (partialCharge >= 1) {
				charge++;
				partialCharge -= 1;

				updateQuickslot();
			}
		}

	}

}
