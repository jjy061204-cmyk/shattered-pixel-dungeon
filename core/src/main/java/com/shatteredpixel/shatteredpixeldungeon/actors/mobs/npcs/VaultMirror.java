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

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HolyTome;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Greatsword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.VaultMirrorSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

public class VaultMirror extends NPC {

	{
		spriteClass = VaultMirrorSprite.class;

		properties.add(Property.IMMOVABLE);
		properties.add(Property.OBJECT);
	}

	@Override
	protected void throwItems() {
		Heap heap = Dungeon.level.heaps.get( pos );
		if (heap != null) {
			Dungeon.level.drop( heap.pickUp(), pos+Dungeon.level.width() ).sprite.drop( pos );
		}
	}

	public Item reward = null;

	public void createReward(HeroClass cls){
		//we create a new generator here as some heroes call RNG here and some don't
		Random.pushGenerator(Random.Long());
			switch (cls) {
				case ELEMENTALIST: {
					//모드: 정령사는 정령이 가득 깃든 숲의 완드. 고유 장비라 금고 밖으로 가지고 나갈 수 없음
					com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand w = new com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand();
					com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.Spirit[] strong = {
							com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.Spirit.FLAME,
							com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.Spirit.FROST,
							com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand.Spirit.SHOCK };
					for (int i = 0; i < w.slots.length; i++) w.slots[i] = Random.element( strong );
					reward = w.identify(false);
					break;
				}
				case VAMPIRE:
					//모드: 뱀파이어는 +8 핏빛 성배 (생명력 가득). 고유 아이템이라 금고 밖으로 가지고 나갈 수 없음
					reward = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail().upgrade(8).identify(false);
					((com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail) reward).fillLife();
					break;
				case WARRIOR: case TAMER:
					reward = (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isKnight(Dungeon.hero) ? new com.shatteredpixel.shatteredpixeldungeon.items.CompleteSeal() : new BrokenSeal()).upgrade().identify(false);
					((BrokenSeal)reward).setGlyph(Armor.Glyph.random());
					break;
				case MAGE:
					//모드: 마도사는 +3 마도서
					if (com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMagus(Dungeon.hero)){
						reward = new com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome().upgrade(3).identify(false);
						break;
					}
					reward = new MagesStaff().upgrade(3).identify(false);
					((MagesStaff)reward).enchant();
					break;
				case GAMBLER:
					//모드: 도박사는 +8 카드덱 (충전 가득)
					reward = new com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck().upgrade(8).identify(false);
					break;
				case ROGUE: case COLLECTOR:
					reward = new CloakOfShadows().upgrade(8).identify(false);
					((CloakOfShadows) reward).directCharge(8);
					break;
				case HUNTRESS:
					reward = new SpiritBow().identify(false);
					((SpiritBow)reward).enchant();
					break;
				case DUELIST:
					reward = new MirrorSword().upgrade(3).identify(false);
					((MeleeWeapon)reward).enchant();
					break;
				case CLERIC:
					reward = new HolyTome().upgrade(8).identify(false);
					((HolyTome) reward).directCharge(8);
					break;
				case MAGIC_KNIGHT:
					//모드: 마법 기사는 마법이 깃든 +3 에테르 점토. 고유 장비라 금고 밖으로 가지고 나갈 수 없음
					reward = new com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay().upgrade(3).identify(false);
					((MeleeWeapon)reward).enchant();
					break;
			}
		Random.popGenerator();
	}

	@Override
	public boolean interact(Char c) {
		if (c instanceof Hero) {
			ShatteredPixelDungeon.runOnRenderThread(new Callback() {
				@Override
				public void call() {
					if (reward != null) {

						String sceneText = Messages.get(VaultMirror.class, "approach") + "\n\n";
						switch (((Hero) c).heroClass){
							case ELEMENTALIST:
								sceneText += Messages.get(VaultMirror.class, "scene_elementalist");
								break;
							case MAGIC_KNIGHT:
								sceneText += Messages.get(VaultMirror.class, "scene_magic_knight");
								break;
							case VAMPIRE:
								sceneText += Messages.get(VaultMirror.class, "scene_vampire");
								break;
							case WARRIOR: case TAMER:
								sceneText += Messages.get(VaultMirror.class, com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isKnight((Hero) c) ? "scene_knight" : "scene_warrior");
								break;
							case MAGE:
								sceneText += Messages.get(VaultMirror.class, com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMagus((Hero) c) ? "scene_magus" : "scene_mage");
								break;
							case ROGUE: case COLLECTOR: case GAMBLER:
								sceneText += Messages.get(VaultMirror.class, "scene_rogue");
								break;
							case HUNTRESS:
								sceneText += Messages.get(VaultMirror.class, "scene_huntress");
								break;
							case DUELIST:
								sceneText += Messages.get(VaultMirror.class, "scene_duelist");
								break;
							case CLERIC:
								sceneText += Messages.get(VaultMirror.class, "scene_cleric");
								break;
						}
						sceneText += "\n\n" + Messages.get(VaultMirror.class, "scene_final");

						GameScene.show(new WndOptions(sprite(),
								Messages.titleCase(name()),
								sceneText,
								Messages.get(VaultMirror.class, "take")) {
							@Override
							protected void onSelect(int index) {
								super.onSelect(index);
								if (index == 0) {
									GameScene.show(new WndTitledMessage(sprite(), Messages.titleCase(name()), Messages.get(VaultMirror.class, "scene_take")));
									if (reward.doPickUp((Hero) c)) {
										GLog.i( Messages.capitalize(Messages.get(Dungeon.hero, "you_now_have", reward.name())) );
									} else {
										Dungeon.level.drop(reward, c.pos).sprite.drop();
									}
									Imp.Quest.mirrorUsed = true;
									reward = null;
								}
							}
						});
					} else {
						GameScene.show(new WndTitledMessage(sprite(), Messages.titleCase(name()), Messages.get(VaultMirror.class, "scene_nothing")));
					}
				}
			});
		}
		return false;
	}

	@Override
	public int defenseSkill( Char enemy ) {
		return INFINITE_EVASION;
	}

	@Override
	public void damage( int dmg, Object src ) {
		//do nothing
	}

	@Override
	public boolean add( Buff buff ) {
		return false;
	}

	@Override
	public boolean reset() {
		return true;
	}

	private static final String REWARD = "reward";

	@Override
	public void storeInBundle(Bundle bundle) {
		super.storeInBundle(bundle);
		if (reward != null) {
			bundle.put(REWARD, reward);
		}
	}

	@Override
	public void restoreFromBundle(Bundle bundle) {
		super.restoreFromBundle(bundle);
		if (bundle.contains(REWARD)){
			reward = (Item) bundle.get(REWARD);
		}
	}

	public static class MirrorSword extends Greatsword {

		{
			//cannot be taken out of the vault
			unique = true;
		}

	}

}
